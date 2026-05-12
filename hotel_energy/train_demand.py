"""Demand model: realized stays → ADR (rate pressure) with temporal holdout + intervals."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from hotel_energy.download import load_hotels_frame
from hotel_energy.features_demand import add_temporal_key, prepare_hotels


def build_demand_frame() -> pd.DataFrame:
    raw = load_hotels_frame()
    df = prepare_hotels(raw)
    df = add_temporal_key(df)
    return df


def temporal_split(df: pd.DataFrame):
    """Train/cal on <=2016 (ordered), test on 2017 — no future leakage."""
    test = df[df["arrival_date_year"] == 2017].copy()
    pool = df[df["arrival_date_year"] < 2017].copy()
    pool = pool.sort_values("arrival_key")
    cut = int(len(pool) * 0.88)
    train = pool.iloc[:cut]
    cal = pool.iloc[cut:]
    return train, cal, test


def train_demand_pipeline(random_state: int = 42) -> dict:
    df = build_demand_frame()
    train, cal, test = temporal_split(df)

    feature_cols = ["month_num", "guests", "stay_nights", "hotel"]
    X_train = train[feature_cols]
    y_train = np.log1p(train["adr"].astype(float))

    X_cal = cal[feature_cols]
    y_cal = np.log1p(cal["adr"].astype(float))

    X_test = test[feature_cols]
    y_test = np.log1p(test["adr"].astype(float))

    tree_pipe = Pipeline(
        steps=[
            (
                "prep",
                ColumnTransformer(
                    transformers=[
                        ("cat", OneHotEncoder(handle_unknown="ignore"), ["hotel"]),
                        ("num", "passthrough", ["month_num", "guests", "stay_nights"]),
                    ]
                ),
            ),
            (
                "model",
                HistGradientBoostingRegressor(
                    max_depth=10,
                    learning_rate=0.05,
                    max_iter=600,
                    min_samples_leaf=20,
                    l2_regularization=0.1,
                    random_state=random_state,
                ),
            ),
        ]
    )

    tree_pipe.fit(X_train, y_train)

    baseline = Pipeline(
        steps=[
            (
                "prep",
                ColumnTransformer(
                    transformers=[
                        ("cat", OneHotEncoder(handle_unknown="ignore"), ["hotel"]),
                        (
                            "num",
                            StandardScaler(),
                            ["month_num", "guests", "stay_nights"],
                        ),
                    ]
                ),
            ),
            ("model", Ridge(alpha=2.0)),
        ]
    )
    baseline.fit(X_train, y_train)

    pred_cal = tree_pipe.predict(X_cal)
    residuals = np.abs(y_cal - pred_cal)
    conformal_q90 = float(np.quantile(residuals, 0.90))

    pred_test_tree = tree_pipe.predict(X_test)
    pred_test_base = baseline.predict(X_test)

    metrics = {
        "test_mae_logadr_tree": float(mean_absolute_error(y_test, pred_test_tree)),
        "test_r2_logadr_tree": float(r2_score(y_test, pred_test_tree)),
        "test_mae_logadr_ridge": float(mean_absolute_error(y_test, pred_test_base)),
        "test_r2_logadr_ridge": float(r2_score(y_test, pred_test_base)),
        "conformal_abs_residual_q90_log": conformal_q90,
        "n_train": int(len(train)),
        "n_cal": int(len(cal)),
        "n_test": int(len(test)),
        "target": "log1p(adr) where adr>0, canceled removed, adr winsorized 99.5%",
        "split_rule": "Train+cal on arrival_date_year<2017 (last 12pct of ordered pool=calibration); test year==2017",
    }

    adr_reference = np.sort(train["adr"].astype(float).values)

    return {
        "tree_pipeline": tree_pipe,
        "baseline_pipeline": baseline,
        "metrics": metrics,
        "adr_reference_sorted": adr_reference,
        "feature_cols": feature_cols,
    }
