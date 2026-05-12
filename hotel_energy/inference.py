"""Load persisted models + metadata for Streamlit."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from hotel_energy.config import (
    ADR_REFERENCE_NPY,
    DEMAND_MODEL,
    ENERGY_MODEL,
    METADATA_JSON,
)
from hotel_energy.integration import adr_to_intensity, combine_energy


@dataclass
class Artifacts:
    demand: Any
    energy: Any
    metadata: dict
    adr_reference: np.ndarray


def load_artifacts(root: Path | None = None) -> Artifacts:
    base = root if root is not None else Path(__file__).resolve().parents[1]
    dem_path = base / "model" / DEMAND_MODEL.name
    en_path = base / "model" / ENERGY_MODEL.name
    meta_path = base / "model" / METADATA_JSON.name
    adr_path = base / "model" / ADR_REFERENCE_NPY.name

    demand = joblib.load(dem_path)
    energy = joblib.load(en_path)
    metadata = json.loads(meta_path.read_text(encoding="utf-8"))
    adr_reference = np.load(adr_path)
    return Artifacts(
        demand=demand, energy=energy, metadata=metadata, adr_reference=adr_reference
    )


def predict_full(
    art: Artifacts,
    month_num: int,
    guests: int,
    stay_nights: int,
    hotel: str,
    building_features: list[float],
    policy_floor: float = 0.38,
    policy_ceiling: float = 1.12,
    policy_gamma: float = 1.15,
) -> dict:
    """building_features order = X1..X8 UCI column order from training_metadata."""
    names = art.metadata["energy_feature_names"]
    if len(building_features) != len(names):
        raise ValueError("Building feature count mismatch")

    Xd = pd.DataFrame(
        [{"month_num": month_num, "guests": guests, "stay_nights": stay_nights, "hotel": hotel}]
    )
    logadr = float(art.demand.predict(Xd)[0])
    pred_adr = float(np.expm1(logadr))

    q = art.metadata.get("conformal_abs_residual_q90_log", 0.08)
    lo = float(np.expm1(max(logadr - q, 0)))
    hi = float(np.expm1(logadr + q))

    intensity = adr_to_intensity(pred_adr, art.adr_reference)

    Xe = pd.DataFrame([dict(zip(names, building_features))])
    loads = art.energy.predict(Xe)[0]
    heat, cool = float(loads[0]), float(loads[1])
    adj_h, adj_c, mult = combine_energy(
        heat,
        cool,
        intensity,
        floor=policy_floor,
        ceiling=policy_ceiling,
        gamma=policy_gamma,
    )

    return {
        "pred_logadr": logadr,
        "pred_adr": pred_adr,
        "adr_interval_low": lo,
        "adr_interval_high": hi,
        "demand_intensity": intensity,
        "policy_multiplier": mult,
        "base_heating": heat,
        "base_cooling": cool,
        "adj_heating": adj_h,
        "adj_cooling": adj_c,
    }
