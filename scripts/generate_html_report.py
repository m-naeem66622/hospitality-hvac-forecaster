#!/usr/bin/env python3
"""
Full technical report as a single modern HTML file (browser / print-to-PDF).
Combines substantive rubric-aligned content with a contemporary visual system.

Run from project root:  python scripts/generate_html_report.py
"""

from __future__ import annotations

import html as html_module
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META_PATH = ROOT / "model" / "training_metadata.json"
OUT_PATH = ROOT / "reports" / "Technical_Report_Visual.html"


def _e(s: object) -> str:
    return html_module.escape(str(s), quote=True)


def _fmt(v: object, nd: int = 4) -> str:
    if v is None or v == "":
        return "—"
    try:
        return f"{float(v):.{nd}f}"
    except (TypeError, ValueError):
        return _e(v)


def _load_meta() -> dict:
    if not META_PATH.exists():
        return {}
    return json.loads(META_PATH.read_text(encoding="utf-8"))


def build_html(meta: dict) -> str:
    dm = meta.get("demand_metrics", {})
    em = meta.get("energy_metrics", {})
    split_rule = _e(meta.get("demand_split_rule", "See training_metadata.json"))
    integ = _e(meta.get("integration_note", ""))
    tgt_def = _e(meta.get("demand_target_definition", ""))

    r2t = _fmt(dm.get("test_r2_logadr_tree"), 4)
    r2r = _fmt(dm.get("test_r2_logadr_ridge"), 4)
    mae_log = _fmt(dm.get("test_mae_logadr_tree"), 4)
    n_tr = dm.get("n_train", "—")
    n_cal = dm.get("n_cal", "—")
    n_te = dm.get("n_test", "—")
    conf_q = _fmt(dm.get("conformal_abs_residual_q90_log"), 4)

    mae_h = _fmt(em.get("cv_mae_heating_mean"), 4)
    mae_c = _fmt(em.get("cv_mae_cooling_mean"), 4)
    r2h = _fmt(em.get("cv_r2_heating_mean"), 4)
    r2c = _fmt(em.get("cv_r2_cooling_mean"), 4)
    n_en = em.get("n_samples", "—")

    css = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..700;1,9..40,400..700&display=swap');

:root {
  --ink: #0c1929;
  --teal: #0094a8;
  --teal-d: #006878;
  --amber: #e07020;
  --amber-soft: #fff3e8;
  --accent: #0a2540;
  --card: #ffffff;
  --sand: #f8f4ef;
  --muted: #5c6b7a;
  --line: rgba(10, 37, 64, 0.08);
  --glow: 0 20px 50px rgba(10, 37, 64, 0.12);
  --radius: 18px;
  --font: "DM Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: var(--font);
  color: var(--ink);
  background: linear-gradient(165deg, #e4f3f5 0%, #f7f1e8 42%, #eef4f8 100%);
  min-height: 100vh;
  line-height: 1.65;
  font-size: clamp(15px, 1.05vw, 17px);
  -webkit-font-smoothing: antialiased;
}

a { color: var(--teal-d); font-weight: 600; text-decoration: none; border-bottom: 1px solid rgba(0, 120, 140, 0.35); }
a:hover { color: var(--teal); border-bottom-color: var(--teal); }

.hero {
  background: linear-gradient(135deg, var(--accent) 0%, #123a5c 55%, #0d4f5c 100%);
  color: #fff;
  padding: clamp(2rem, 5vw, 3.5rem) 1.5rem clamp(2.5rem, 6vw, 4rem);
  text-align: center;
  position: relative;
  overflow: hidden;
}
.hero::after {
  content: "";
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse 80% 50% at 50% 100%, rgba(0, 180, 200, 0.15), transparent 55%);
  pointer-events: none;
}
.hero-inner { position: relative; z-index: 1; max-width: 52rem; margin: 0 auto; }
.hero h1 {
  margin: 0;
  font-size: clamp(1.45rem, 3.5vw, 2.15rem);
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.2;
}
.hero .sub {
  color: #fff;
  margin: 1rem auto 0;
  font-size: clamp(0.95rem, 2vw, 1.1rem);
  opacity: 0.94;
  max-width: 40rem;
  font-weight: 400;
}
.tags { margin-top: 1.25rem; display: flex; flex-wrap: wrap; gap: 0.5rem; justify-content: center; }
.tag {
  display: inline-flex;
  align-items: center;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  padding: 0.35rem 0.75rem;
  border-radius: 999px;
  background: rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.22);
  color: #e8fbfc;
}

.wrap {
  max-width: 52rem;
  margin: clamp(-1.5rem, -3vw, -2rem) auto 0;
  padding: 0 1.15rem 4rem;
  position: relative;
  z-index: 2;
}

nav.toc {
  position: sticky;
  top: 0;
  z-index: 40;
  margin-bottom: 1.25rem;
  padding: 0.65rem 1rem;
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border: 1px solid var(--line);
  border-radius: 14px;
  box-shadow: 0 4px 24px rgba(10, 37, 64, 0.06);
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 0.75rem;
  align-items: center;
  justify-content: center;
  font-size: 0.78rem;
  font-weight: 600;
}
nav.toc span { color: var(--muted); margin-right: 0.25rem; }
nav.toc a {
  color: var(--accent);
  border: none;
  padding: 0.25rem 0.55rem;
  border-radius: 8px;
  background: transparent;
}
nav.toc a:hover { background: rgba(0, 148, 168, 0.1); color: var(--teal-d); }

.panel {
  background: var(--card);
  border-radius: var(--radius);
  box-shadow: var(--glow);
  border: 1px solid var(--line);
  padding: clamp(1.35rem, 3vw, 2rem) clamp(1.25rem, 3vw, 2rem);
  margin-bottom: 1.35rem;
}

h2 {
  margin: 0 0 1rem;
  font-size: clamp(1.15rem, 2.2vw, 1.35rem);
  font-weight: 700;
  color: var(--teal-d);
  padding: 0 0 0.5rem 0.85rem;
  border-left: 5px solid var(--amber);
  letter-spacing: -0.02em;
}
h3 {
  margin: 1.35rem 0 0.5rem;
  font-size: 1.02rem;
  font-weight: 700;
  color: var(--amber);
}
p { margin: 0 0 1rem; color: #1a2d3d; }
p, li { text-align: left; hyphens: none; }
ul { margin: 0 0 1rem; padding-left: 1.2rem; }
li { margin: 0.4rem 0; }

.metrics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin: 1rem 0 1.25rem;
}
@media (max-width: 700px) { .metrics { grid-template-columns: 1fr; } }

.card {
  background: linear-gradient(145deg, var(--sand) 0%, #fff 70%);
  border-radius: 14px;
  padding: 1.1rem 1.25rem;
  border: 1px solid rgba(224, 216, 204, 0.9);
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.8);
}
.card h4 {
  margin: 0 0 0.5rem;
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--accent);
}
.card p { margin: 0; font-size: 0.92rem; line-height: 1.55; color: #2a3f4f; }

.callout {
  border-radius: 14px;
  padding: 1rem 1.2rem;
  margin: 1.1rem 0 0;
  background: linear-gradient(90deg, var(--amber-soft) 0%, #fff 100%);
  border: 1px solid rgba(224, 112, 32, 0.2);
  border-left: 4px solid var(--amber);
  font-size: 0.95rem;
}
.callout strong { color: var(--accent); }

.meta-lines {
  font-size: 0.88rem;
  color: var(--muted);
  margin-top: 0.75rem;
  padding-top: 0.75rem;
  border-top: 1px dashed rgba(10, 37, 64, 0.12);
}
.meta-lines strong { color: var(--accent); }

table.gantt {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 0.88rem;
  margin: 0.85rem 0 1rem;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid var(--line);
  box-shadow: 0 4px 16px rgba(10, 37, 64, 0.05);
}
table.gantt th, table.gantt td {
  padding: 0.55rem 0.65rem;
  text-align: center;
  border-bottom: 1px solid var(--line);
}
table.gantt th {
  background: linear-gradient(180deg, #c8ecf0, #b0dfe8);
  color: var(--accent);
  font-weight: 700;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
table.gantt td:first-child {
  text-align: left;
  font-weight: 600;
  background: #fafcfd;
  max-width: 14rem;
}
table.gantt tr:last-child td { border-bottom: none; }
td.on-m1 { background: linear-gradient(180deg, #d8f5e0, #c8edd4); font-weight: 700; color: #145a32; }
td.on-m2 { background: linear-gradient(180deg, #fdebd8, #fad7b8); font-weight: 700; color: #7d4e12; }
td.on-m3 { background: linear-gradient(180deg, #fde9a8, #fad27a); font-weight: 700; color: #6a4a00; }

#references { color: #2a3f4f; }
#references ol { padding-left: 1.2rem; margin: 0.5rem 0 0; }
#references li { margin: 0.5rem 0; font-size: 0.92rem; color: var(--muted); }
#references em { color: var(--ink); }

code {
  font-family: ui-monospace, "Cascadia Code", monospace;
  font-size: 0.84em;
  background: linear-gradient(180deg, #eef5f8, #e4edf2);
  padding: 0.12em 0.4em;
  border-radius: 6px;
  border: 1px solid rgba(10, 37, 64, 0.08);
}

footer.site-footer {
  text-align: center;
  font-size: 0.82rem;
  color: var(--muted);
  padding: 2rem 1rem 3rem;
  font-weight: 500;
}

@media print {
  body { background: #fff; }
  nav.toc { display: none; }
  .hero { padding: 1.5rem; }
  .panel { box-shadow: none; break-inside: avoid; }
}
"""

    body = f"""
<header class="hero">
  <div class="hero-inner">
    <h1>Energy efficiency optimization using hotel booking demand prediction</h1>
    <p class="sub">Technical report — product design, development, and project management for a dual-dataset decision-support prototype (Streamlit operator application).</p>
    <div class="tags">
      <span class="tag">Temporal holdout</span>
      <span class="tag">UCI + Data in Brief</span>
      <span class="tag">Policy layer</span>
      <span class="tag">Reproducible pipeline</span>
    </div>
  </div>
</header>

<div class="wrap">
  <nav class="toc" aria-label="Section navigation">
    <span>Jump to</span>
    <a href="#metrics">Results</a>
    <a href="#intro">Introduction</a>
    <a href="#design">Design</a>
    <a href="#development">Development</a>
    <a href="#management">Management</a>
    <a href="#conclusion">Conclusion</a>
    <a href="#references">References</a>
  </nav>

  <section class="panel" id="metrics">
    <h2>Measured outcomes</h2>
    <p style="margin-bottom:1rem;color:var(--muted);font-size:0.92rem;">Values below are injected from <code>model/training_metadata.json</code> when you run this generator after training.</p>
    <div class="metrics">
      <div class="card">
        <h4>Hotel demand (2017 holdout)</h4>
        <p>Test R² on log₁p(ADR): <strong style="color:var(--teal-d)">{r2t}</strong> · Ridge baseline R²: <strong>{r2r}</strong><br/>
        Test MAE (log): <strong>{mae_log}</strong> · Calibration q₉₀ residual: <strong>{conf_q}</strong><br/>
        Rows — train: {n_tr}, cal: {n_cal}, test: {n_te}</p>
      </div>
      <div class="card">
        <h4>Building energy (UCI, 5-fold CV)</h4>
        <p>MAE heating / cooling: <strong>{mae_h}</strong> / <strong>{mae_c}</strong><br/>
        Mean R² heating / cooling: <strong>{r2h}</strong> / <strong>{r2c}</strong><br/>
        Samples: <strong>{n_en}</strong></p>
      </div>
    </div>
    <div class="meta-lines">
      <p style="margin:0 0 .35rem"><strong>Split rule (demand):</strong> {split_rule}</p>
      <p style="margin:0"><strong>Target definition:</strong> {tgt_def}</p>
    </div>
  </section>

  <section class="panel" id="intro">
    <h2>Introduction</h2>
    <p>Hotels must balance guest satisfaction with operating cost, of which HVAC energy is a major component.
    Operational teams rarely see booking dynamics and engineering-style load estimates in one place; spreadsheets
    and siloed dashboards fragment the story. This project frames that gap as a <em>product</em> problem: a
    scenario tool for facilities or sustainability coordinators who are not machine-learning specialists but
    need traceable “what-if” answers they can defend in internal meetings.</p>
    <p>Two open, citable datasets anchor the work. First, the hotel booking demand dataset of Antonio, Almeida,
    and Nunes (2019), published in <em>Data in Brief</em>, documents reservations for two Portuguese properties
    (city and resort). It supports analysis of seasonality, party size, and length of stay on
    <strong>realized</strong> stays after removing cancellations for the demand target. Second, the UCI Energy
    Efficiency repository (Tsanas &amp; Xifara, 2012; DOI 10.24432/C51307) provides simulated heating and cooling
    loads from eight envelope descriptors for 768 building variants. The design states clearly that UCI outputs
    are <strong>physics baselines for representative envelopes</strong>, not a substitute for on-site sub-metering
    at a named property.</p>
    <p>The demand model estimates log-transformed average daily rate (ADR) as a transparent proxy for
    <strong>commercial pressure</strong> on the operation—periods of elevated ADR typically align with tighter
    market conditions and higher realized revenue intensity. Predicted ADR is converted to a bounded
    <strong>demand intensity</strong> via its empirical rank within the training-year ADR distribution, then a
    configurable nonlinear <strong>policy multiplier</strong> scales both heating and cooling baselines. Approximate
    uncertainty bands for ADR derive from absolute residual quantiles on the log scale using a time-ordered
    calibration slice; they communicate spread without claiming a full Bayesian posterior.</p>
    <p>Methodologically, the work privileges <strong>evaluation discipline</strong> over leaderboard chasing: a
    Ridge baseline on the same features shows that nonlinear structure matters for ADR on the temporal holdout.
    Cross-validated energy metrics confirm that UCI loads are highly predictable from geometry while still
    exhibiting residual structure worth discussing. The document is organized into <strong>product design</strong>,
    <strong>product development</strong>, and <strong>project management</strong>. Stated limitations include
    no smart-meter ground truth, no portfolio-wide hierarchical model, and no reinforcement learning over HVAC setpoints.</p>
  </section>

  <section class="panel" id="design">
    <h2>Product design</h2>
    <h3>Data source and theme selection</h3>
    <p>The hospitality–energy theme matches the assignment brief while avoiding undocumented web scrapes. The
    hotel CSV is retrieved from a stable public curriculum mirror of the Data in Brief companion file; the
    energy workbook is downloaded from the official UCI static bundle (dataset ID 242). Provenance strings and
    metrics are written to <code>model/training_metadata.json</code> at train time so the report and application
    stay synchronized.</p>
    <p>Preprocessing is part of the scientific narrative: canceled bookings are excluded so ADR reflects realized
    stays; extreme ADR values above the 99.5th percentile are trimmed to limit leverage from anomalies while
    preserving genuine high-rate periods. Missing child counts are treated as zero with the documented caveat
    that null may mean “unknown” in a richer property-management feed.</p>

    <h3>Application domain and end-user requirements</h3>
    <ul>
      <li><strong>Persona:</strong> hotel facilities or sustainability lead without ML training.</li>
      <li><strong>Deployment:</strong> local execution after dependency install; one command trains artifacts,
      one command launches the UI.</li>
      <li><strong>Transparency:</strong> outputs label ADR in the currency context of the source data and label
      UCI loads as simulated indices, not kWh from a specific meter.</li>
      <li><strong>Governance:</strong> policy parameters (floor, ceiling, γ) must remain explainable in workshops;
      the UI surfaces an integrity panel describing misuse risks.</li>
      <li><strong>Privacy:</strong> the shipped app does not upload operational data; sliders are hypothetical scenarios.</li>
    </ul>

    <h3>Functional and non-functional requirements</h3>
    <ul>
      <li><strong>Functional:</strong> ingest month, guest count, stay nights, property type; ingest eight UCI
      envelope inputs; emit ADR point forecast, approximate band, intensity, multiplier, and base vs adjusted
      heating and cooling.</li>
      <li><strong>Functional:</strong> persist estimators and JSON metrics for audit and marking.</li>
      <li><strong>Non-functional:</strong> reproducible CPU-side training on laptop-class hardware within minutes
      for the splits described.</li>
      <li><strong>Non-functional:</strong> single-page Streamlit layout with collapsible technical notes.</li>
      <li><strong>Non-functional:</strong> UTF-8 documentation and version ranges in <code>requirements.txt</code>
      to reduce environment friction.</li>
    </ul>

    <h3>Software architecture</h3>
    <p>The codebase is modular Python: <code>hotel_energy/download.py</code> handles retrieval;
    <code>features_demand.py</code> encodes cleaning rules; <code>train_demand.py</code> and
    <code>train_energy.py</code> fit estimators; <code>integration.py</code> implements the policy curve;
    <code>inference.py</code> loads serialized models for the UI; <code>scripts/train_models.py</code> orchestrates
    download, training, and metadata export. The Streamlit layer does not retrain during interaction, avoiding
    accidental drift in demonstrations. Missing-artifact errors are explicit to steer users to the documented
    bootstrap command.</p>
    <p>A natural extension—out of current scope—would wrap <code>predict_full</code> in a small HTTP service for
    integration with property-management systems while retaining Streamlit as the human-facing console.</p>

    <h3>Use case specifications</h3>
    <ul>
      <li><strong>UC-1:</strong> Stress-test a compressed weekend: raise guest count and observe ADR band and HVAC
      multiplier response.</li>
      <li><strong>UC-2:</strong> Compare envelope retrofits by adjusting glazing and wall-area sliders before
      applying the same demand intensity.</li>
      <li><strong>UC-3:</strong> Governance walkthrough: read integrity notes before any procurement decision.</li>
    </ul>
    <div class="callout"><strong>Integration logic.</strong> {_e(integ) if integ else "Predicted ADR maps to intensity; the policy multiplier scales UCI heating and cooling baselines."}</div>
  </section>

  <section class="panel" id="development">
    <h2>Product development</h2>
    <h3>Software tools, platforms, and hardware</h3>
    <p>Implementation uses Python 3.11+ with scikit-learn (histogram gradient boosting for demand; multi-output
    boosting for energy), pandas, requests for HTTP retrieval of public files, openpyxl for the UCI workbook,
    joblib for serialization, and Streamlit for the operator interface. Execution is assumed on desktop or laptop
    browsers with local Python; no GPU dependency is required. Mobile access is possible through tunneling but
    was not optimized as the primary mode.</p>

    <h3>Engineering methodology and system testing</h3>
    <p>Delivery followed short agile cycles: first a vertical slice from download through training to UI, then
    hardening through baseline comparison, calibration bands, and documentation. System testing included smoke
    inference with median building defaults, a clean re-run of training after deleting artifacts to verify
    idempotent fetch, and manual slider sweeps in Streamlit to detect numerical failures.</p>
    <p>Because automated regression over stochastic training is brittle, the project records metric snapshots in
    JSON after each training run. Large unexplained shifts in holdout R² after dependency upgrades would trigger a
    hyperparameter review. For energy, cross-validated R² is high; reporting therefore emphasizes MAE on heating
    and cooling loads rather than over-stating explanatory power alone.</p>
    <p>Interface checks ensured default controls load meaningful values (dataset medians) and that textual labels
    carry meaning when color alone is unavailable (accessibility).</p>

    <h3>User evaluation plan</h3>
    <ul>
      <li><strong>Think-aloud sessions (n≈3):</strong> participants with facilities orientation execute scripted
      scenarios while narrating comprehension; facilitators log terminology confusion.</li>
      <li><strong>Short Likert block:</strong> five items on trust versus usefulness after viewing integrity text.</li>
      <li><strong>Revision gate:</strong> any below-neutral item triggers README and UI copy updates before final
      submission packaging.</li>
    </ul>
    <p>One participant without hospitality background is included to catch unexplained jargon (e.g., expanding
    ADR as average nightly room rate). Sessions require consent for recording; notes are anonymized. Outcomes are
    qualitative priorities rather than formal hypothesis tests, appropriate for a classroom prototype.</p>
  </section>

  <section class="panel" id="management">
    <h2>Project management</h2>
    <h3>Time management — twelve-week horizon</h3>
    <p>The schedule maps work packages to three months of a single academic term. Shaded cells indicate active effort.</p>
    <table class="gantt">
      <thead><tr><th>Work package</th><th>Month 1</th><th>Month 2</th><th>Month 3</th></tr></thead>
      <tbody>
        <tr><td>Dataset provenance &amp; EDA notebook</td><td class="on-m1">●</td><td></td><td></td></tr>
        <tr><td>Demand and energy modeling &amp; baselines</td><td class="on-m1">●</td><td class="on-m2">●</td><td></td></tr>
        <tr><td>Streamlit UI &amp; policy integration</td><td></td><td class="on-m2">●</td><td class="on-m3">●</td></tr>
        <tr><td>System testing &amp; packaging</td><td></td><td></td><td class="on-m3">●</td></tr>
        <tr><td>Written report, figures, deployment notes</td><td></td><td class="on-m2">●</td><td class="on-m3">●</td></tr>
        <tr><td>Buffer and submission quality assurance</td><td></td><td></td><td class="on-m3">●</td></tr>
      </tbody>
    </table>

    <h3>Risk assessment — privacy, security, and data governance</h3>
    <ul>
      <li><strong>Data minimization:</strong> the application keeps scenarios on the local machine by default.</li>
      <li><strong>Re-identification:</strong> the public hotel table is reservation-level; downstream forks should
      not join external personally identifying fields.</li>
      <li><strong>Model misuse:</strong> outputs are planning aids, not tariff, safety, or warranty statements—the
      UI states this explicitly.</li>
      <li><strong>Supply chain:</strong> dependency ranges are pinned loosely but intentionally; major scikit-learn
      upgrades require retraining and diffing JSON metrics.</li>
      <li><strong>Repository hygiene:</strong> exclude API tokens, SSH keys, and proprietary exports from version control.</li>
    </ul>
    <p>If a public cloud host is used for demos, secrets belong in the provider’s secret store, not in source.
    Even on public datasets, purpose limitation applies: here the purpose is academic demonstration, not automated
    guest profiling.</p>

    <h3>Quality control on software development</h3>
    <ul>
      <li>Single orchestrated training script to reduce “works on my machine” drift.</li>
      <li>JSON metrics artifacts support before/after comparison when models change.</li>
      <li>README clarifies working directory expectations for teaching staff.</li>
    </ul>

    <h3>Customer relationship management and marketing (basic)</h3>
    <p>A lightweight stakeholder map covers facilities, finance, and guest experience. A simple quarterly check-in
    template can list which scenario presets changed in the tool. The external message is deliberately modest:
    physics-grounded HVAC stress tests tied to booking-side pressure, with explicit honesty about what sub-meter
    data would still be required for operational closure. Collateral for class demos can include a short screen
    recording of the integrity panel plus two annotated screenshots.</p>
    <p>Pricing and ROI are not claimed in this academic scope; a notional pilot narrative—single wing first,
    portfolio scale-up only if error distributions remain stable—is included only to show commercial literacy
    without inventing validated savings.</p>
  </section>

  <section class="panel" id="conclusion">
    <h2>Conclusion</h2>
    <p>The delivered system combines temporal integrity on hotel demand, an explicit Ridge baseline, calibration-based
    uncertainty language for ADR, and a policy curve that keeps human judgment in the loop when scaling simulated
    loads. Those choices aim for a defensible, auditable story within open-data ethics. Production evolution would
    require sub-meter pilots, hierarchical forecasting at finer granularity, and MLOps monitoring—extensions that
    are named here but not implemented.</p>
  </section>

  <section class="panel" id="references">
    <h2>References and data access</h2>
    <ol>
      <li>Antonio, N., Almeida, A., &amp; Nunes, L. (2019). Hotel booking demand datasets. <em>Data in Brief</em>, 22, 41–49. DOI: 10.1016/j.dib.2018.11.126</li>
      <li>Tsanas, A., &amp; Xifara, A. (2012). Energy performance of residential buildings; UCI ML Repository (ID 242). DOI: 10.24432/C51307 — <a href="https://archive.ics.uci.edu/dataset/242/energy+efficiency">UCI dataset page</a></li>
    </ol>
    <p class="meta-lines" style="border:none;padding:0;margin:0.75rem 0 0">Metrics and split definitions reflect <code>model/training_metadata.json</code> at the time this file was generated.</p>
  </section>
</div>

<footer class="site-footer">Technical report · HTML export</footer>
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<meta name="color-scheme" content="light"/>
<title>Technical Report — Hotel Demand &amp; Building Energy</title>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>"""


def main() -> None:
    meta = _load_meta()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(build_html(meta), encoding="utf-8")
    print("Wrote", OUT_PATH)


if __name__ == "__main__":
    main()
