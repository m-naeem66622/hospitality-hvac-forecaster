"""UCI Energy Efficiency — multi-target heating / cooling load."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold
from sklearn.multioutput import MultiOutputRegressor

from hotel_energy.download import load_energy_frame


def train_energy_model(random_state: int = 42) -> dict:
    df = load_energy_frame()
    feature_cols = [c for c in df.columns if c.startswith("X")]
    target_cols = [c for c in df.columns if c.startswith("Y")]
    X = df[feature_cols].astype(float)
    y = df[target_cols].astype(float)

    model = MultiOutputRegressor(
        HistGradientBoostingRegressor(
            max_depth=8,
            learning_rate=0.06,
            max_iter=400,
            min_samples_leaf=10,
            l2_regularization=0.05,
            random_state=random_state,
        )
    )

    cv = KFold(n_splits=5, shuffle=True, random_state=random_state)
    maes, r2s = [], []
    for tr, va in cv.split(X):
        model.fit(X.iloc[tr], y.iloc[tr])
        pred = model.predict(X.iloc[va])
        maes.append(mean_absolute_error(y.iloc[va], pred, multioutput="raw_values"))
        r2s.append(r2_score(y.iloc[va], pred, multioutput="raw_values"))
    model.fit(X, y)
    pred_full = model.predict(X)
    metrics = {
        "cv_mae_heating_mean": float(np.mean([m[0] for m in maes])),
        "cv_mae_cooling_mean": float(np.mean([m[1] for m in maes])),
        "cv_r2_heating_mean": float(np.mean([r[0] for r in r2s])),
        "cv_r2_cooling_mean": float(np.mean([r[1] for r in r2s])),
        "fit_mae_heating": float(
            mean_absolute_error(y.iloc[:, 0], pred_full[:, 0])
        ),
        "fit_mae_cooling": float(
            mean_absolute_error(y.iloc[:, 1], pred_full[:, 1])
        ),
        "feature_names": feature_cols,
        "target_names": target_cols,
        "n_samples": int(len(X)),
    }
    return {"model": model, "metrics": metrics, "X_columns": feature_cols}
