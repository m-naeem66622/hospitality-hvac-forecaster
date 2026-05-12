# Hotel demand × building energy

## Objective

Predict commercial demand pressure from realized hotel bookings (Antonio et al., 2019) and baseline heating/cooling loads from building physics (UCI Energy Efficiency, Tsanas & Xifara). Combine them with a documented policy layer so outputs are interpretable for facilities staff — not raw model dumps.

## Trusted data sources (cite in your report)

1. **Hotel booking demand (H1/H2 Portugal properties)**
   - Primary publication: Antonio, N., Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. _Data in Brief_, 22, 41–49. DOI: [10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126)
   - This project downloads the same CSV via the R4DS TidyTuesday curriculum mirror (documented snapshot of the _Data in Brief_ dataset).

2. **Energy efficiency (768 simulated buildings)**
   - [UCI Machine Learning Repository, dataset ID 242](https://archive.ics.uci.edu/dataset/242/energy+efficiency)
   - DOI: [10.24432/C51307](https://doi.org/10.24432/C51307)

## Targets and splits

- **Demand model:** predicts log1p(ADR) on non-canceled stays after removing extreme ADR tails. ADR is used as a transparent “rate pressure / commercial intensity” proxy for occupancy-driven stress (document the interpretation).
- **Train + calibration pool:** arrival years strictly before 2017, time-ordered; last 12% of that pool used only to set a conformal-style residual quantile for UI bands.
- **Test:** all arrivals in 2017 (true temporal holdout).
- **Baseline:** Ridge on the same features to report lift (see `model/training_metadata.json`).
- **Energy model:** multi-output histogram gradient boosting on UCI X1–X8 with 5-fold CV metrics persisted next to the estimator.

## Integration

Predicted ADR is mapped to [0, 1] via the empirical CDF of training ADR, then a nonlinear `policy_multiplier` (configurable floor / ceiling / gamma) scales both heating and cooling loads. UCI loads are building-physics baselines, not substitutes for on-site smart-meter data — the UI states this explicitly.

## Tools and technologies

Python 3.11+, scikit-learn, pandas, Streamlit, openpyxl, requests, joblib.

## Installation

```bash
cd <project_root>
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## First-time model build

```bash
python scripts/train_models.py
```

This downloads data into `data/raw/` and writes `model/*.joblib` plus `model/training_metadata.json` (required before running the app).

## Execution

```bash
streamlit run app.py
```

In the title row, a compact red **Technical report** button (Streamlit primary style) sits beside the heading. It opens the report page (embeds `reports/Technical_Report_Visual.html`). Generate that file with:

```bash
python scripts/generate_html_report.py
```

Then commit `reports/` (including the HTML) so Streamlit Cloud can show the embedded report.

## Live deployment (Streamlit Cloud)

**URL:** [https://hospitality-hvac-forecaster.streamlit.app/](https://hospitality-hvac-forecaster.streamlit.app/)

Push the repo to GitHub, then in [Streamlit Community Cloud](https://streamlit.io/cloud) create an app with main file `app.py` (Python 3.11). Commit `model/` so inference loads without training on Cloud. Commit `reports/Technical_Report_Visual.html` as well so the in-app technical report page works. The live URL is stored in `project_info.json` for the report scripts.

## Inputs

- Hotel context: month, guests, stay nights, property type (City vs Resort).
- Building physics sliders: UCI features X1–X8 (defaults = dataset medians).
- Optional policy tuning: floor, ceiling, gamma for the load multiplier curve.

## Outputs

- Predicted ADR (EUR) with approximate uncertainty band from calibration residual quantiles on the log scale.
- Demand intensity (0–1) and policy multiplier.
- Base vs adjusted heating/cooling load (UCI units).

## Technical report (Word + visual HTML)

After training (so `model/training_metadata.json` exists), from project root:

```bash
pip install python-docx   # if not already installed
python scripts/generate_report.py      # -> reports/Technical_Report_Submission.docx
python scripts/generate_html_report.py # -> reports/Technical_Report_Visual.html
```

If the brief asks for Word only, hand in the `.docx`; the HTML is optional for your own use.

## EDA notebook

`notebook/01_quick_eda.ipynb` — run Jupyter from project root (or open in VS Code). Requires matplotlib + seaborn (see `requirements.txt`). Produces figures you can paste into the report.
