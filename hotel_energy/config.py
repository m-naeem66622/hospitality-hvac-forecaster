from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
MODEL_DIR = ROOT / "model"
IMAGES_DIR = ROOT / "images"

HOTELS_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/"
    "master/data/2020/2020-02-11/hotels.csv"
)
ENERGY_ZIP_URL = "https://archive.ics.uci.edu/static/public/242/energy+efficiency.zip"

HOTELS_CSV = DATA_RAW / "hotels.csv"
ENERGY_XLSX = DATA_RAW / "ENB2012_data.xlsx"

DEMAND_MODEL = MODEL_DIR / "demand_hist_gbr.joblib"
ENERGY_MODEL = MODEL_DIR / "energy_multi_hist_gbr.joblib"
METADATA_JSON = MODEL_DIR / "training_metadata.json"
ADR_REFERENCE_NPY = MODEL_DIR / "adr_reference_sorted.npy"

MONTH_MAP = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12,
}
