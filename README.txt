================================================================================
HOTEL DEMAND × BUILDING ENERGY — STANDALONE PROTOTYPE
================================================================================

OBJECTIVE
---------
Predict commercial demand pressure from realized hotel bookings (Antonio et
al., 2019) and baseline heating/cooling loads from building physics (UCI
Energy Efficiency, Tsanas & Xifara). Combine them with a documented policy
layer so outputs are interpretable for facilities staff — not raw model dumps.

TRUSTED DATA SOURCES (cite in your report)
-----------------------------------------
1) Hotel booking demand (H1/H2 Portugal properties)
   - Primary publication: Antonio, N., Almeida, A., & Nunes, L. (2019). Hotel
     booking demand datasets. Data in Brief, 22, 41-49.
     DOI: 10.1016/j.dib.2018.11.126
   - This project downloads the same CSV via the R4DS TidyTuesday curriculum
     mirror (documented snapshot of the Data in Brief dataset).

2) Energy Efficiency (768 simulated buildings)
   - UCI Machine Learning Repository, dataset ID 242.
     https://archive.ics.uci.edu/dataset/242/energy+efficiency
   - DOI: 10.24432/C51307

TARGETS & SPLITS (what makes this non-generic)
-----------------------------------------------
- Demand model: predicts log1p(ADR) on non-canceled stays after removing
  extreme ADR tails. ADR is used as a transparent "rate pressure / commercial
  intensity" proxy for occupancy-driven stress (document the interpretation).
- Train+calibration pool: arrival years < 2017, time-ordered; last 12% of
  that pool used only to set a conformal-style residual quantile for UI bands.
- Test: all arrivals in 2017 (true temporal holdout).
- Baseline: Ridge on the same features to report lift (see training_metadata.json).
- Energy model: Multi-output Histogram Gradient Boosting on UCI X1–X8 with
  5-fold CV metrics persisted next to the estimator.

INTEGRATION
-----------
Predicted ADR is mapped to [0,1] via the empirical CDF of training ADR, then a
nonlinear policy_multiplier (configurable floor/ceiling/gamma) scales both
heating and cooling loads. UCI loads are building-physics baselines, not
substitutes for on-site smart-meter data — the UI states this explicitly.

TOOLS & TECHNOLOGIES
--------------------
Python 3.11+, scikit-learn, pandas, Streamlit, openpyxl, requests, joblib.

INSTALLATION
------------
  cd <project_root>
  python -m venv .venv
  source .venv/bin/activate          (Windows: .venv\Scripts\activate)
  pip install -r requirements.txt

FIRST-TIME MODEL BUILD
----------------------
  python scripts/train_models.py
This downloads data into data/raw/ and writes model/*.joblib plus
model/training_metadata.json (required before running the app).

EXECUTION
---------
  streamlit run app.py

INPUTS
------
- Hotel context: month, guests, stay nights, property type (City vs Resort).
- Building physics sliders: UCI features X1–X8 (defaults = dataset medians).
- Optional policy tuning: floor, ceiling, gamma for the load multiplier curve.

OUTPUTS
-------
- Predicted ADR (EUR) with approximate uncertainty band from calibration
  residual quantiles on the log scale.
- Demand intensity (0–1) and policy multiplier.
- Base vs adjusted heating/cooling load (UCI units).

TECHNICAL REPORT (WORD + VISUAL HTML)
-------------------------------------
After training (so model/training_metadata.json exists), from project root:

  pip install python-docx          # if not already installed
  python scripts/generate_report.py
    -> writes reports/Technical_Report_Submission.docx
       (colored headings, callout tables, Gantt-style table, ~2000 words, word count line)

  python scripts/generate_html_report.py
    -> writes reports/Technical_Report_Visual.html
       (open in browser; optional print-to-PDF for portfolio)

Submit the .docx if your brief requires Word/OpenDoc only; keep the HTML for demos.

EDA NOTEBOOK
------------
  notebook/01_quick_eda.ipynb
Run Jupyter from project root (or open in VS Code). Requires matplotlib + seaborn
(see requirements.txt). Produces figures you can paste into the report.

OPTIONAL CLOUD DEPLOY
---------------------
See DEPLOY.md for Streamlit Community Cloud (GitHub + committed model/ folder).

================================================================================
