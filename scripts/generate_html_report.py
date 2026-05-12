#!/usr/bin/env python3
"""
Full technical report as one styled HTML file (browser or print to PDF).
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

    pi_path = ROOT / "project_info.json"
    deploy_url = ""
    deploy_name = "Open live app"
    if pi_path.exists():
        try:
            pi = json.loads(pi_path.read_text(encoding="utf-8"))
            deploy_url = str(pi.get("streamlit_app_url", "")).strip()
            deploy_name = str(pi.get("streamlit_app_name", deploy_name)).strip() or deploy_name
        except json.JSONDecodeError:
            pass
    deploy_bar = ""
    deploy_card = ""
    if deploy_url:
        deploy_bar = (
            f'<div class="deploy-bar"><a class="btn-live" href="{deploy_url}" '
            'target="_blank" rel="noopener noreferrer">'
            + _e(deploy_name)
            + " ↗</a></div>"
        )
        deploy_card = (
            '<div class="card deploy-span"><h4>Live deployment</h4><p>Streamlit Community Cloud: '
            f'<a class="inline-live" href="{deploy_url}" target="_blank" rel="noopener noreferrer">'
            + _e(deploy_url)
            + "</a>. Same behaviour as <code>streamlit run app.py</code> when the <code>model/</code> folder is in the repo.</p></div>"
        )

    deploy_para = ""
    if deploy_url:
        deploy_para = (
            f'<p>The app is also on Streamlit Community Cloud: <a class="inline-live" href="{deploy_url}" '
            f'target="_blank" rel="noopener noreferrer">{_e(deploy_url)}</a>. '
            "It should match the local run apart from cold start delay on the free tier.</p>"
        )

    css = """
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500..800;1,9..144,500..800&family=Source+Sans+3:ital,wght@0,400..700;1,400..700&display=swap');

:root {
  --bg-deep: #050d18;
  --bg-mid: #0c1a2e;
  --ink: #0d1828;
  --ink-soft: #2c3d4f;
  --muted: #5a6d7e;
  --line: rgba(15, 35, 55, 0.09);
  --line-strong: rgba(15, 35, 55, 0.14);
  --gold: #c9a227;
  --gold-soft: rgba(201, 162, 39, 0.12);
  --teal: #0d8b9e;
  --teal-bright: #12b8c9;
  --teal-dim: #085a6b;
  --surface: #ffffff;
  --surface-2: #f7f9fc;
  --warm-tint: #faf6f0;
  --shadow-sm: 0 2px 12px rgba(5, 20, 40, 0.06);
  --shadow-lg: 0 28px 80px rgba(5, 18, 40, 0.14), 0 4px 16px rgba(5, 18, 40, 0.06);
  --radius: 22px;
  --radius-sm: 14px;
  --font-body: "Source Sans 3", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-display: "Fraunces", Georgia, "Times New Roman", serif;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: var(--font-body);
  color: var(--ink);
  background-color: #e8eef5;
  background-image:
    radial-gradient(ellipse 120% 80% at 50% -20%, rgba(18, 184, 201, 0.18), transparent 50%),
    radial-gradient(ellipse 70% 50% at 100% 30%, rgba(201, 162, 39, 0.08), transparent 45%),
    radial-gradient(ellipse 60% 40% at 0% 80%, rgba(13, 139, 158, 0.1), transparent 50%),
    linear-gradient(180deg, #dfe8f2 0%, #eef2f8 40%, #e4ebf4 100%);
  min-height: 100vh;
  line-height: 1.62;
  font-size: clamp(15px, 1.02vw, 17px);
  font-weight: 450;
  letter-spacing: 0.01em;
  -webkit-font-smoothing: antialiased;
}

a {
  color: var(--teal-dim);
  font-weight: 600;
  text-decoration: none;
  border-bottom: 1px solid rgba(8, 90, 107, 0.35);
  transition: color 0.15s ease, border-color 0.15s ease;
}
a:hover { color: var(--teal); border-bottom-color: var(--teal-bright); }
.card a.inline-live, .btn-live { border-bottom: none !important; }

.hero {
  position: relative;
  color: #fff;
  text-align: center;
  padding: clamp(2.5rem, 7vw, 4.25rem) 1.5rem clamp(3rem, 8vw, 4.5rem);
  overflow: hidden;
  background:
    radial-gradient(ellipse 100% 120% at 50% 120%, rgba(18, 184, 201, 0.22), transparent 55%),
    radial-gradient(ellipse 60% 80% at 10% 20%, rgba(201, 162, 39, 0.15), transparent 50%),
    linear-gradient(155deg, var(--bg-deep) 0%, var(--bg-mid) 42%, #0a2538 72%, #062a32 100%);
}
.hero::before {
  content: "";
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
  background-size: 48px 48px;
  mask-image: radial-gradient(ellipse 90% 70% at 50% 40%, black 20%, transparent 100%);
  pointer-events: none;
}
.hero::after {
  content: "";
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 5px;
  background: linear-gradient(90deg, transparent, var(--gold), var(--teal-bright), transparent);
  opacity: 0.95;
}
.hero-inner { position: relative; z-index: 1; max-width: 56rem; margin: 0 auto; }
.hero-kicker {
  display: inline-block;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  color: rgba(255,255,255,0.55);
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid rgba(255,255,255,0.12);
}
.hero h1 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.65rem, 4.2vw, 2.55rem);
  font-weight: 650;
  font-optical-sizing: auto;
  letter-spacing: -0.035em;
  line-height: 1.12;
  text-wrap: balance;
  text-shadow: 0 2px 40px rgba(0,0,0,0.25);
}
.hero .sub {
  margin: 1.2rem auto 0;
  max-width: 38rem;
  font-size: clamp(0.98rem, 1.9vw, 1.12rem);
  font-weight: 400;
  line-height: 1.55;
  color: rgba(255,255,255,0.82);
}
.tags { margin-top: 1.4rem; display: flex; flex-wrap: wrap; gap: 0.45rem; justify-content: center; }
.tag {
  display: inline-flex;
  align-items: center;
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  padding: 0.4rem 0.85rem;
  border-radius: 999px;
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.14);
  color: rgba(255,248,235,0.95);
  backdrop-filter: blur(6px);
}
.deploy-bar { margin-top: 1.5rem; display: flex; justify-content: center; flex-wrap: wrap; gap: 0.75rem; }
.btn-live {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  background: linear-gradient(180deg, #fff 0%, #f0f4f8 100%);
  color: var(--bg-deep) !important;
  font-weight: 700;
  font-size: 0.9rem;
  padding: 0.7rem 1.5rem;
  border-radius: 999px;
  border: none !important;
  box-shadow: 0 6px 28px rgba(0,0,0,0.28), inset 0 1px 0 rgba(255,255,255,0.9);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.btn-live:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 36px rgba(0,0,0,0.32);
  color: var(--teal-dim) !important;
}

.wrap {
  counter-reset: rsection;
  max-width: 56rem;
  margin: clamp(-2rem, -4vw, -2.75rem) auto 0;
  padding: 0 1.25rem 4.5rem;
  position: relative;
  z-index: 2;
}

nav.toc {
  position: sticky;
  top: 0.65rem;
  z-index: 40;
  margin-bottom: 1.5rem;
  padding: 0.55rem 0.75rem;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(16px) saturate(1.4);
  -webkit-backdrop-filter: blur(16px) saturate(1.4);
  border: 1px solid var(--line);
  border-radius: 999px;
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 0.5rem;
  align-items: center;
  justify-content: center;
  font-size: 0.74rem;
  font-weight: 600;
}
nav.toc span.toc-label { color: var(--muted); margin-right: 0.15rem; font-weight: 500; letter-spacing: 0.04em; text-transform: uppercase; font-size: 0.65rem; }
nav.toc a {
  color: var(--ink);
  border: none;
  padding: 0.35rem 0.65rem;
  border-radius: 999px;
  background: transparent;
}
nav.toc a:hover { background: var(--gold-soft); color: var(--teal-dim); }

.panel {
  background: var(--surface);
  border-radius: var(--radius);
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--line);
  padding: clamp(1.5rem, 3.5vw, 2.25rem) clamp(1.35rem, 3.2vw, 2.1rem);
  margin-bottom: 1.5rem;
  position: relative;
}
.panel::before {
  counter-increment: rsection;
  content: "";
  position: absolute;
  left: 0;
  top: 1.25rem;
  bottom: 1.25rem;
  width: 4px;
  border-radius: 4px;
  background: linear-gradient(180deg, var(--gold) 0%, var(--teal) 100%);
  opacity: 0.85;
}

h2 {
  margin: 0 0 1.1rem;
  padding-left: 0.85rem;
  font-family: var(--font-display);
  font-size: clamp(1.2rem, 2.4vw, 1.45rem);
  font-weight: 650;
  color: var(--ink);
  letter-spacing: -0.025em;
  line-height: 1.25;
}
h2 .sec-num {
  display: block;
  font-family: var(--font-body);
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--teal);
  margin-bottom: 0.35rem;
}
h3 {
  margin: 1.5rem 0 0.55rem;
  font-size: 1.02rem;
  font-weight: 700;
  color: var(--teal-dim);
  letter-spacing: -0.015em;
}
p { margin: 0 0 1rem; color: var(--ink-soft); }
p.lead { font-size: 1.02rem; color: var(--ink); }
p, li { text-align: left; hyphens: none; }
ul { margin: 0 0 1rem; padding-left: 1.15rem; }
li { margin: 0.45rem 0; }

.metrics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.1rem;
  margin: 1.15rem 0 1.35rem;
}
.deploy-span { grid-column: 1 / -1; }
@media (max-width: 720px) { .metrics { grid-template-columns: 1fr; } }

.card {
  background: linear-gradient(145deg, var(--warm-tint) 0%, var(--surface) 55%);
  border-radius: var(--radius-sm);
  padding: 1.15rem 1.3rem;
  border: 1px solid var(--line-strong);
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.85), var(--shadow-sm);
}
.card h4 {
  margin: 0 0 0.85rem;
  font-size: 0.68rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--ink);
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--line);
}
.card p { margin: 0; font-size: 0.93rem; line-height: 1.58; color: var(--ink-soft); }

.stat-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.65rem 0.85rem;
}
@media (max-width: 480px) { .stat-grid { grid-template-columns: 1fr; } }
.stat {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}
.stat-num {
  font-family: var(--font-display);
  font-size: clamp(1.15rem, 2.5vw, 1.35rem);
  font-weight: 700;
  color: var(--teal-dim);
  letter-spacing: -0.02em;
  line-height: 1.1;
}
.stat-lbl {
  font-size: 0.72rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--muted);
}

.callout {
  border-radius: var(--radius-sm);
  padding: 1.05rem 1.25rem;
  margin: 1.15rem 0 0;
  background: linear-gradient(105deg, var(--gold-soft) 0%, #fff 55%);
  border: 1px solid rgba(201, 162, 39, 0.25);
  border-left: 4px solid var(--gold);
  font-size: 0.96rem;
  box-shadow: var(--shadow-sm);
}
.callout strong { color: var(--ink); }

.meta-lines {
  font-size: 0.87rem;
  color: var(--muted);
  margin-top: 0.85rem;
  padding-top: 0.85rem;
  border-top: 1px dashed var(--line-strong);
}
.meta-lines strong { color: var(--ink); }

.metrics-caption {
  margin: 0 0 1rem;
  color: var(--muted);
  font-size: 0.88rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}
.metrics-caption::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--teal);
  box-shadow: 0 0 0 3px rgba(13, 139, 158, 0.2);
}

table.gantt {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 0.86rem;
  margin: 0.9rem 0 1rem;
  border-radius: var(--radius-sm);
  overflow: hidden;
  border: 1px solid var(--line-strong);
  box-shadow: var(--shadow-sm);
}
table.gantt th, table.gantt td {
  padding: 0.6rem 0.7rem;
  text-align: center;
  border-bottom: 1px solid var(--line);
}
table.gantt th {
  background: linear-gradient(180deg, #0e4a5c, #0a3a4a);
  color: #fff;
  font-weight: 700;
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
table.gantt td:first-child {
  text-align: left;
  font-weight: 600;
  background: var(--surface-2);
  max-width: 14rem;
  color: var(--ink);
}
table.gantt tr:last-child td { border-bottom: none; }
td.on-m1 { background: linear-gradient(180deg, #d4f0e3, #bfe8d4); font-weight: 700; color: #145a32; }
td.on-m2 { background: linear-gradient(180deg, #fdebd8, #fad7b8); font-weight: 700; color: #7d4e12; }
td.on-m3 { background: linear-gradient(180deg, #fde9a8, #fad27a); font-weight: 700; color: #6a4a00; }

#references { color: var(--ink-soft); }
#references ol {
  padding-left: 0;
  margin: 0.5rem 0 0;
  list-style: none;
  counter-reset: ref;
}
#references li {
  counter-increment: ref;
  margin: 0.65rem 0;
  padding-left: 2.5rem;
  position: relative;
  font-size: 0.93rem;
  color: var(--muted);
  line-height: 1.55;
}
#references li::before {
  content: counter(ref);
  position: absolute;
  left: 0;
  top: 0.1rem;
  width: 1.65rem;
  height: 1.65rem;
  border-radius: 8px;
  background: linear-gradient(135deg, var(--teal) 0%, var(--teal-dim) 100%);
  color: #fff;
  font-size: 0.72rem;
  font-weight: 800;
  font-family: var(--font-body);
  text-align: center;
  line-height: 1.65rem;
}
#references em { color: var(--ink); }

code {
  font-family: ui-monospace, "Cascadia Code", "Consolas", monospace;
  font-size: 0.84em;
  font-weight: 500;
  background: linear-gradient(180deg, #eef4f8, #e3ecf4);
  padding: 0.14em 0.45em;
  border-radius: 7px;
  border: 1px solid var(--line);
}

footer.site-footer {
  text-align: center;
  font-size: 0.8rem;
  color: var(--muted);
  padding: 2.25rem 1rem 3.5rem;
  font-weight: 500;
  letter-spacing: 0.04em;
}
footer.site-footer .footer-mark {
  display: block;
  width: 48px;
  height: 3px;
  margin: 0 auto 1rem;
  border-radius: 2px;
  background: linear-gradient(90deg, var(--gold), var(--teal));
  opacity: 0.7;
}

@media print {
  body { background: #fff; }
  nav.toc { display: none; }
  .hero { padding: 1.75rem; break-after: avoid; }
  .panel { box-shadow: none; break-inside: avoid; border: 1px solid #ccc; }
  .panel::before { print-color-adjust: exact; -webkit-print-color-adjust: exact; }
}
"""

    body = f"""
<header class="hero">
  <div class="hero-inner">
    <span class="hero-kicker">Technical report</span>
    <h1>Energy efficiency optimization using hotel booking demand prediction</h1>
    <p class="sub">Design, development, and project management — hotel demand and UCI building loads in Streamlit.</p>
    <div class="tags">
      <span class="tag">2017 holdout</span>
      <span class="tag">UCI + booking data</span>
      <span class="tag">Policy curve</span>
      <span class="tag">Saved models + JSON</span>
    </div>
    {deploy_bar}
  </div>
</header>

<div class="wrap">
  <nav class="toc" aria-label="Section navigation">
    <span class="toc-label">Jump to</span>
    <a href="#metrics">Results</a>
    <a href="#intro">Introduction</a>
    <a href="#design">Design</a>
    <a href="#development">Development</a>
    <a href="#management">Management</a>
    <a href="#conclusion">Conclusion</a>
    <a href="#references">References</a>
  </nav>

  <section class="panel" id="metrics">
    <h2><span class="sec-num">Results</span>Measured outcomes</h2>
    <p class="metrics-caption">Values from <code>model/training_metadata.json</code> after your last train.</p>
    <div class="metrics">
      <div class="card">
        <h4>Hotel demand (2017 holdout)</h4>
        <div class="stat-grid">
          <div class="stat"><span class="stat-num">{r2t}</span><span class="stat-lbl">Tree R² (log ADR)</span></div>
          <div class="stat"><span class="stat-num">{r2r}</span><span class="stat-lbl">Ridge R² baseline</span></div>
          <div class="stat"><span class="stat-num">{mae_log}</span><span class="stat-lbl">Test MAE (log)</span></div>
          <div class="stat"><span class="stat-num">{conf_q}</span><span class="stat-lbl">Cal. q₉₀ residual</span></div>
        </div>
        <p style="margin-top:.9rem;padding-top:.75rem;border-top:1px solid var(--line);font-size:0.88rem;color:var(--muted);margin-bottom:0">Rows — train: {n_tr}, cal: {n_cal}, test: {n_te}</p>
      </div>
      <div class="card">
        <h4>Building energy (UCI, 5-fold CV)</h4>
        <div class="stat-grid">
          <div class="stat"><span class="stat-num">{mae_h}</span><span class="stat-lbl">MAE heating</span></div>
          <div class="stat"><span class="stat-num">{mae_c}</span><span class="stat-lbl">MAE cooling</span></div>
          <div class="stat"><span class="stat-num">{r2h}</span><span class="stat-lbl">Mean R² heat</span></div>
          <div class="stat"><span class="stat-num">{r2c}</span><span class="stat-lbl">Mean R² cool</span></div>
        </div>
        <p style="margin-top:.9rem;padding-top:.75rem;border-top:1px solid var(--line);font-size:0.88rem;color:var(--muted);margin-bottom:0">Samples: <strong style="color:var(--ink-soft)">{n_en}</strong></p>
      </div>
      {deploy_card}
    </div>
    <div class="meta-lines">
      <p style="margin:0 0 .35rem"><strong>Split rule (demand):</strong> {split_rule}</p>
      <p style="margin:0"><strong>Target definition:</strong> {tgt_def}</p>
    </div>
  </section>

  <section class="panel" id="intro">
    <h2><span class="sec-num">Context</span>Introduction</h2>
    <p>Hotels spend a lot on HVAC. Booking data and rough load numbers usually sit in different places, so this work
    builds a small Streamlit tool for facilities or sustainability staff who are not ML experts but want simple
    what-if numbers they can explain in a meeting.</p>
    <p>Two public datasets are used. Antonio, Almeida, and Nunes (2019), in <em>Data in Brief</em>, publish hotel
    reservations for two Portuguese hotels (city and resort). After dropping cancellations, ADR and stay patterns
    describe realised stays. Tsanas and Xifara (2012), archived on UCI (DOI 10.24432/C51307), give simulated heating and
    cooling loads from eight building variables. The write-up states plainly that those UCI values are simulation outputs
    for generic envelopes, not readings from a real meter on a named building.</p>
    <p>The demand side model predicts log(1+ADR) as a simple pressure signal. The rank of predicted ADR inside the
    training-year ADR list is turned into a 0–1 intensity, and the policy curve scales heating and cooling. Wide bands on ADR
    come from the 90% absolute residual on the log scale on a held-out calibration slice—they are a rough guide, not a full uncertainty model.</p>
    <p>A Ridge model on the same inputs sets a baseline so the report can show that a tree model adds value on the 2017 holdout.
    Energy scores come from 5-fold CV on UCI. The three main sections follow the module hand-in: design, development, and project management.
    What is not done here: no on-site meter data, no multi-hotel hierarchy, and no control of real HVAC hardware.</p>
  </section>

  <section class="panel" id="design">
    <h2><span class="sec-num">Specification</span>Product design</h2>
    <h3>Data source and theme selection</h3>
    <p>The brief asked for hospitality plus energy. The hotel CSV is the public TidyTuesday copy of the Data in Brief file.
    The energy table is the official UCI zip (dataset 242). Citations are in README.md and the JSON next to the models.</p>
    <p>Cancellations are removed before modelling ADR. Very large ADR values above the 99.5th percentile are cut so a few bad rows do not dominate.
    Missing child counts are filled with zero; in a real PMS export that field might need a different rule.</p>

    <h3>Application domain and end-user requirements</h3>
    <ul>
      <li><strong>Persona:</strong> hotel facilities or sustainability lead without ML training.</li>
      <li><strong>Deployment:</strong> local install; one command trains, one starts the UI.</li>
      <li><strong>Transparency:</strong> outputs label ADR in the currency context of the source data and label
      UCI loads as simulated indices, not kWh from a specific meter.</li>
      <li><strong>Governance:</strong> policy parameters (floor, ceiling, γ) should stay explainable in a meeting;
      the app has a short “limitations” section.</li>
      <li><strong>Privacy:</strong> the shipped app does not upload operational data; sliders are hypothetical scenarios.</li>
    </ul>

    <h3>Functional and non-functional requirements</h3>
    <ul>
      <li><strong>Functional:</strong> take month, guest count, stay nights, property type, and eight UCI envelope fields as inputs; return ADR forecast, band, intensity, multiplier, and base vs adjusted heating and cooling.</li>
      <li><strong>Functional:</strong> save models and JSON metrics next to the code for the hand-in.</li>
      <li><strong>Non-functional:</strong> training should finish on a normal laptop CPU in a few minutes for the splits used.</li>
      <li><strong>Non-functional:</strong> Streamlit stays on one page with an expander that lists model limits.</li>
      <li><strong>Non-functional:</strong> UTF-8 README.md and requirements.txt so the project opens on different lab PCs.</li>
    </ul>

    <h3>Software architecture</h3>
    <p>Code is split into small modules instead of one giant notebook. <code>hotel_energy/download.py</code> fetches files;
    <code>features_demand.py</code> cleans the hotel table; <code>train_demand.py</code> and <code>train_energy.py</code> fit the models;
    <code>integration.py</code> holds the multiplier; <code>inference.py</code> loads the saved models for Streamlit.
    <code>scripts/train_models.py</code> downloads data, trains both models, and writes <code>training_metadata.json</code>.</p>
    <p>The app does not retrain when someone moves a slider. If the files are missing it shows an error that tells you to run the training script.
    JSON next to the models stores split rules and CV numbers so you can compare two runs without digging through notebooks.</p>
    <p>A possible later step—not built here—would be a small REST service around the same predict function if a hotel system ever needed machine-to-machine calls.</p>

    <h3>Use case specifications</h3>
    <ul>
      <li><strong>UC-1:</strong> raise guest count and watch ADR band and load multiplier move.</li>
      <li><strong>UC-2:</strong> change wall area or glazing sliders to compare envelope options before applying demand scaling.</li>
      <li><strong>UC-3:</strong> read the limitation notes before treating numbers as procurement facts.</li>
    </ul>
    <div class="callout"><strong>Integration logic.</strong> {_e(integ) if integ else "Predicted ADR maps to intensity; the policy multiplier scales UCI heating and cooling baselines."}</div>
  </section>

  <section class="panel" id="development">
    <h2><span class="sec-num">Build &amp; test</span>Product development</h2>
    <h3>Software tools, platforms, and hardware</h3>
    <p>Implementation uses Python 3.11+ with scikit-learn (histogram gradient boosting for demand; multi-output
    boosting for energy), pandas, requests for HTTP retrieval of public files, openpyxl for the UCI workbook,
    joblib for serialization, and Streamlit for the operator interface. Execution is assumed on desktop or laptop
    browsers with local Python; no GPU dependency is required. Mobile access is possible through tunneling but
    was not optimized as the primary mode.</p>

    <h3>Engineering methodology and system testing</h3>
    <p>Work moved in short loops: first get data, train, and show a page; then add the baseline model, the calibration band, and the README.md.
    Tests were: run predict on defaults, delete the model folder and run training again to check downloads still work, and drag every Streamlit slider to see that nothing crashes.</p>
    <p>Automated unit tests around random forests are fragile, so the main check is to look at the JSON metrics after each retrain. If demand R² on 2017 jumps far outside a normal band after a library upgrade, the settings need another look.
    Energy R² on UCI is high; the write-up leans on MAE on heat and cool instead of only R².</p>
    <p>Sliders default to dataset medians so the first screen looks sensible. Labels are written out so the page still makes sense without colour alone.</p>

    <h3>User evaluation plan</h3>
    <ul>
      <li><strong>Think-aloud sessions (n≈3):</strong> participants with facilities orientation execute scripted
      scenarios while narrating comprehension; facilitators log terminology confusion.</li>
      <li><strong>Short questionnaire:</strong> five Likert items on trust and usefulness after reading the limitation notes.</li>
      <li><strong>Revision gate:</strong> any below-neutral item triggers README.md and UI copy updates before final
      submission packaging.</li>
    </ul>
    <p>One tester should not work in hotels so jargon (e.g. ADR) is explained in plain English. Recorded sessions need consent. Results are informal notes, not formal statistics.</p>
  </section>

  <section class="panel" id="management">
    <h2><span class="sec-num">Delivery</span>Project management</h2>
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
      <li><strong>Supply chain:</strong> keep dependency versions sensible; after a big scikit-learn jump, retrain and read the JSON again.</li>
      <li><strong>Repository hygiene:</strong> exclude API tokens, SSH keys, and proprietary exports from version control.</li>
    </ul>
    <p>Do not put API keys or private hotel exports in Git. If the app is on Streamlit Cloud, secrets belong in the host UI, not in the repo. Public data here is only used for the module demo, not for live guest profiling.</p>

    <h3>Quality control on software development</h3>
    <ul>
      <li>One command trains everything to cut setup drift.</li>
      <li>JSON metrics file to compare numbers before and after a change.</li>
      <li>README.md says to run commands from the project root.</li>
    </ul>

    <h3>Customer relationship management and marketing (basic)</h3>
    <p>Stakeholders named in the map are facilities, finance, and guest experience. The pitch line kept simple: booking pressure plus envelope sliders give rough load stress numbers, and the meter on site would still be needed for real savings work. Demo material can be two screenshots and a short screen capture of the limitation panel.</p>
    {deploy_para}
    <p>No price or ROI is claimed; the story is only that a pilot wing could be compared to bills before rolling anything out wider.</p>
    <p>README.md lists how to train and run; wiring a live PMS feed is out of scope for the module.</p>
  </section>

  <section class="panel" id="conclusion">
    <h2><span class="sec-num">Wrap-up</span>Conclusion</h2>
    <p>The stack is a 2017 holdout on demand, a Ridge baseline, hand-set bands on ADR, and a manual policy curve on loads.
    That is enough for a clear module hand-in on open data. Further work would need real meter data and a proper ops plan in industry.</p>
  </section>

  <section class="panel" id="references">
    <h2><span class="sec-num">Sources</span>References and data access</h2>
    <ol>
      <li>Antonio, N., Almeida, A., &amp; Nunes, L. (2019). Hotel booking demand datasets. <em>Data in Brief</em>, 22, 41–49. DOI: 10.1016/j.dib.2018.11.126</li>
      <li>Tsanas, A., &amp; Xifara, A. (2012). Energy performance of residential buildings; UCI ML Repository (ID 242). DOI: 10.24432/C51307 — <a href="https://archive.ics.uci.edu/dataset/242/energy+efficiency">UCI dataset page</a></li>
    </ol>
    <p class="meta-lines" style="border:none;padding:0;margin:0.75rem 0 0">Metrics and splits match <code>model/training_metadata.json</code> from the last local train.</p>
  </section>
</div>

<footer class="site-footer"><span class="footer-mark" aria-hidden="true"></span>Hotel demand · building energy · technical report</footer>
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<meta name="color-scheme" content="light"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<title>Technical report — hotel demand &amp; building energy</title>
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
