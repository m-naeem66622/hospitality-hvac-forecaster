#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from hotel_energy.download import download_energy_uci, download_hotels  # noqa: E402


def main() -> None:
    p1 = download_hotels()
    p2 = download_energy_uci()
    print("Hotels:", p1)
    print("Energy:", p2)


if __name__ == "__main__":
    main()
