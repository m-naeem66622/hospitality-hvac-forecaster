"""
Streamlit operator console: hotel demand → intensity → scaled building loads.
Run: streamlit run app.py   (train models first: python scripts/train_models.py)
"""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from hotel_energy.config import METADATA_JSON, MONTH_MAP
from hotel_energy.inference import load_artifacts, predict_full

ROOT = Path(__file__).resolve().parent


@st.cache_resource
def _artifacts():
    return load_artifacts(ROOT)


def _defaults() -> dict:
    if METADATA_JSON.exists():
        return json.loads(METADATA_JSON.read_text(encoding="utf-8"))
    return {}


def main() -> None:
    st.set_page_config(
        page_title="Hotel demand × building energy",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("Hotel demand × building energy")
    st.caption(
        "Trusted data: Antonio et al. (2019) hotel bookings · UCI Energy Efficiency (DOI 10.24432/C51307)"
    )

    try:
        art = _artifacts()
    except Exception as exc:  # noqa: BLE001
        st.error(
            "Models not found. From the project root run:\n\n`python scripts/train_models.py`\n\n"
            f"Details: {exc}"
        )
        return

    meta = _defaults()
    defs = meta.get("default_building_features", {})
    names = meta.get("energy_feature_names", [])
    pol = meta.get("policy_defaults", {"floor": 0.38, "ceiling": 1.12, "gamma": 1.15})

    month_label = st.sidebar.selectbox(
        "Arrival month",
        list(MONTH_MAP.keys()),
        index=6,
        help="Maps to month number for the demand model.",
    )
    month_num = MONTH_MAP[month_label]

    hotel = st.sidebar.selectbox(
        "Property",
        ["City Hotel", "Resort Hotel"],
        index=1,
        help="H1 = Resort, H2 = City in the original study.",
    )
    guests = st.sidebar.slider("Guests (adults+children+babies)", 1, 8, 2)
    stay_nights = st.sidebar.slider("Length of stay (nights)", 1, 30, 3)

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Policy curve** (scales physics loads)")
    p_floor = st.sidebar.slider("Floor multiplier", 0.15, 0.6, float(pol["floor"]), 0.01)
    p_ceil = st.sidebar.slider("Ceiling multiplier", 0.9, 1.5, float(pol["ceiling"]), 0.01)
    p_gamma = st.sidebar.slider("Curve gamma (>1 = gentler at low demand)", 0.8, 2.0, float(pol["gamma"]), 0.05)

    st.subheader("Building physics (UCI X1–X8)")
    st.caption(
        "Relative compactness, surface areas, height, glazing — see UCI dataset description for units."
    )
    cols = st.columns(4)
    feats: list[float] = []
    labels = [
        ("X1", "Relative compactness"),
        ("X2", "Surface area (m²)"),
        ("X3", "Wall area (m²)"),
        ("X4", "Roof area (m²)"),
        ("X5", "Overall height (m)"),
        ("X6", "Orientation (2–5)"),
        ("X7", "Glazing area (0–1)"),
        ("X8", "Glazing area distribution (1–5)"),
    ]
    for i, (code, desc) in enumerate(labels):
        c = cols[i % 4]
        default = float(defs.get(code, 0.5))
        feats.append(
            float(
                c.number_input(
                    f"{code}: {desc}",
                    value=default,
                    format="%.4f",
                    key=f"nf_{code}",
                )
            )
        )

    out = predict_full(
        art,
        month_num=month_num,
        guests=guests,
        stay_nights=stay_nights,
        hotel=hotel,
        building_features=feats,
        policy_floor=p_floor,
        policy_ceiling=p_ceil,
        policy_gamma=p_gamma,
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Predicted ADR (EUR)", f"{out['pred_adr']:.2f}")
    m2.metric("ADR band (≈90%)", f"{out['adr_interval_low']:.0f} – {out['adr_interval_high']:.0f}")
    m3.metric("Demand intensity", f"{out['demand_intensity']:.2f}")
    m4.metric("Load multiplier", f"{out['policy_multiplier']:.2f}")

    a1, a2 = st.columns(2)
    with a1:
        st.markdown("**Base loads (UCI model)**")
        st.write(
            {
                "Heating load (Y1)": round(out["base_heating"], 3),
                "Cooling load (Y2)": round(out["base_cooling"], 3),
            }
        )
    with a2:
        st.markdown("**Adjusted loads (after demand policy)**")
        st.write(
            {
                "Heating": round(out["adj_heating"], 3),
                "Cooling": round(out["adj_cooling"], 3),
            }
        )

    with st.expander("Integrity notes (read this in demos)"):
        st.markdown(
            """
- **ADR ≠ occupancy count.** Here ADR is a *transparent commercial-pressure proxy*
  learned from realized stays; intensity is its rank vs historical ADR on the training years.
- **UCI loads ≠ your hotel’s kWh meter.** They are physics-based simulation targets for
  a *representative* envelope; the product scales that baseline under demand stress.
- **Uncertainty** is a split-conformal style band from held-out ordered calibration rows
  (see `training_metadata.json`), not a full Bayesian posterior.
            """.strip()
        )

    with st.expander("Training snapshot"):
        st.json(
            {
                "demand_metrics": meta.get("demand_metrics"),
                "energy_metrics": meta.get("energy_metrics"),
                "split": meta.get("demand_split_rule"),
            }
        )


if __name__ == "__main__":
    main()
