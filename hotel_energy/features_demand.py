"""Demand-side feature/target construction (Antonio et al. hotel bookings)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from hotel_energy.config import MONTH_MAP


def prepare_hotels(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["children"] = pd.to_numeric(out["children"], errors="coerce").fillna(0)
    out["babies"] = pd.to_numeric(out["babies"], errors="coerce").fillna(0)
    out["adults"] = pd.to_numeric(out["adults"], errors="coerce").fillna(0)
    out["guests"] = out["adults"] + out["children"] + out["babies"]
    out["stay_nights"] = out["stays_in_weekend_nights"] + out["stays_in_week_nights"]
    out["month_num"] = out["arrival_date_month"].map(MONTH_MAP)
    out = out.dropna(subset=["month_num", "guests", "stay_nights", "adr"])
    out = out[out["is_canceled"] == 0]
    out = out[(out["adr"] > 0) & (out["adr"] < out["adr"].quantile(0.995))]
    out = out[(out["guests"] > 0) & (out["stay_nights"] > 0)]
    return out


def add_temporal_key(df: pd.DataFrame) -> pd.DataFrame:
    """Sortable date proxy for leakage-safe splits."""
    out = df.copy()
    months = out["arrival_date_month"].map(MONTH_MAP)
    out["arrival_key"] = (
        out["arrival_date_year"].astype(int) * 100 + months.astype(int)
    )
    return out
