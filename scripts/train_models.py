#!/usr/bin/env python3
"""Download data if missing, train both models, save joblib files and training_metadata.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from hotel_energy.config import (  # noqa: E402
    ADR_REFERENCE_NPY,
    DEMAND_MODEL,
    ENERGY_MODEL,
    METADATA_JSON,
    MODEL_DIR,
)
from hotel_energy.download import (  # noqa: E402
    download_energy_uci,
    download_hotels,
    load_energy_frame,
)
from hotel_energy.train_demand import train_demand_pipeline  # noqa: E402
from hotel_energy.train_energy import train_energy_model  # noqa: E402


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    (ROOT / "images").mkdir(parents=True, exist_ok=True)

    print("Fetching datasets …")
    download_hotels()
    download_energy_uci()

    print("Training demand (temporal split, HGBR vs Ridge baseline) …")
    dem = train_demand_pipeline()
    joblib.dump(dem["tree_pipeline"], DEMAND_MODEL)
    np.save(ADR_REFERENCE_NPY, dem["adr_reference_sorted"])

    print("Training energy (multi-output HGBR, 5-fold CV) …")
    eng = train_energy_model()
    joblib.dump(eng["model"], ENERGY_MODEL)

    meta = {
        "datasets": [
            {
                "name": "Hotel booking demand (H1/H2)",
                "citation": "Antonio, N., Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. Data in Brief, 22, 41-49. DOI:10.1016/j.dib.2018.11.126",
                "access": "Curated mirror: R4DS TidyTuesday (same CSV as Data in Brief companion)",
            },
            {
                "name": "UCI Energy Efficiency",
                "citation": "Tsanas, A., & Xifara, A. (2012). Accurate quantitative estimation of energy performance of residential buildings using statistical machine learning tools. Energy and Buildings, 49, 560-567. UCI ML Repository ID 242. DOI:10.24432/C51307",
                "access": "https://archive.ics.uci.edu/dataset/242/energy+efficiency",
            },
        ],
        "demand_target_definition": dem["metrics"]["target"],
        "demand_split_rule": dem["metrics"]["split_rule"],
        "demand_metrics": {k: v for k, v in dem["metrics"].items() if k not in ("target", "split_rule")},
        "demand_feature_cols": dem["feature_cols"],
        "conformal_abs_residual_q90_log": dem["metrics"]["conformal_abs_residual_q90_log"],
        "energy_metrics": eng["metrics"],
        "energy_feature_names": eng["X_columns"],
        "policy_defaults": {"floor": 0.38, "ceiling": 1.12, "gamma": 1.15},
        "default_building_features": load_energy_frame()[eng["X_columns"]]
        .median()
        .astype(float)
        .to_dict(),
        "integration_note": (
            "ADR from the booking model feeds a 0–1 intensity via rank in the training ADR list; "
            "the policy multiplier scales UCI heating and cooling (simulation, not a real meter)."
        ),
    }
    METADATA_JSON.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Wrote:", DEMAND_MODEL)
    print("Wrote:", ENERGY_MODEL)
    print("Wrote:", METADATA_JSON)
    print("Wrote:", ADR_REFERENCE_NPY)
    print("Demand test R2 (log1p ADR):", round(dem["metrics"]["test_r2_logadr_tree"], 4))
    print("Energy CV MAE (heat, cool):", round(eng["metrics"]["cv_mae_heating_mean"], 4), round(eng["metrics"]["cv_mae_cooling_mean"], 4))


if __name__ == "__main__":
    main()
