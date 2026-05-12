"""Fetch datasets from documented primary / curriculum mirrors."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pandas as pd
import requests

from hotel_energy.config import (
    DATA_RAW,
    ENERGY_XLSX,
    ENERGY_ZIP_URL,
    HOTELS_CSV,
    HOTELS_URL,
)


def ensure_raw_dir() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)


def download_hotels(timeout: int = 120) -> Path:
    ensure_raw_dir()
    if HOTELS_CSV.exists() and HOTELS_CSV.stat().st_size > 1_000_000:
        return HOTELS_CSV
    r = requests.get(HOTELS_URL, timeout=timeout)
    r.raise_for_status()
    HOTELS_CSV.write_bytes(r.content)
    return HOTELS_CSV


def download_energy_uci(timeout: int = 60) -> Path:
    ensure_raw_dir()
    if ENERGY_XLSX.exists():
        return ENERGY_XLSX
    r = requests.get(ENERGY_ZIP_URL, timeout=timeout)
    r.raise_for_status()
    zf = zipfile.ZipFile(io.BytesIO(r.content))
    with zf.open("ENB2012_data.xlsx") as z:
        ENERGY_XLSX.write_bytes(z.read())
    return ENERGY_XLSX


def load_hotels_frame() -> pd.DataFrame:
    download_hotels()
    return pd.read_csv(HOTELS_CSV, low_memory=False)


def load_energy_frame() -> pd.DataFrame:
    download_energy_uci()
    return pd.read_excel(ENERGY_XLSX, engine="openpyxl")
