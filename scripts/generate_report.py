#!/usr/bin/env python3
"""
Build the submission Word (.docx) technical report with colored headings,
callout-style tables, bullets, Gantt, and an explicit word count.
Run from project root:  python scripts/generate_report.py
Requires: pip install python-docx
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

META_PATH = ROOT / "model" / "training_metadata.json"
OUT_DIR = ROOT / "reports"
OUT_DOCX = OUT_DIR / "Technical_Report_Submission.docx"


def _shade_cell(cell, hex_fill: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def _style_headings(doc) -> None:
    from docx.shared import Pt, RGBColor

    palette = {
        0: RGBColor(18, 58, 92),  # title navy
        1: RGBColor(0, 120, 140),  # H1 teal
        2: RGBColor(204, 102, 0),  # H2 amber
        3: RGBColor(70, 90, 120),  # H3 slate
    }
    for level in (1, 2, 3):
        try:
            st = doc.styles[f"Heading {level}"]
            st.font.color.rgb = palette[level]
            st.font.bold = True
            if level == 1:
                st.font.size = Pt(18)
            elif level == 2:
                st.font.size = Pt(14)
            else:
                st.font.size = Pt(12)
        except KeyError:
            pass
    try:
        t = doc.styles["Title"]
        t.font.color.rgb = palette[0]
        t.font.size = Pt(26)
        t.font.bold = True
    except KeyError:
        pass


def _callout(doc, title: str, body: str, fill: str = "E8F6F8") -> None:
    """Light table = visual 'card' instead of plain gray walls of text."""
    from docx.shared import Pt

    t = doc.add_table(rows=1, cols=1)
    t.autofit = True
    cell = t.rows[0].cells[0]
    _shade_cell(cell, fill)
    p0 = cell.paragraphs[0]
    r0 = p0.add_run(title + "\n")
    r0.bold = True
    r0.font.size = Pt(11)
    r1 = p0.add_run(body)
    r1.font.size = Pt(10)
    doc.add_paragraph()


def _bullets(doc, items: list[str]) -> None:
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def _load_meta() -> dict:
    if not META_PATH.exists():
        return {}
    return json.loads(META_PATH.read_text(encoding="utf-8"))


def build_document() -> tuple[object, int]:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, RGBColor

    meta = _load_meta()
    dm = meta.get("demand_metrics", {})
    em = meta.get("energy_metrics", {})

    doc = Document()
    _style_headings(doc)

    # --- Cover band (table mimics colored hero strip) ---
    hero = doc.add_table(rows=1, cols=1)
    hc = hero.rows[0].cells[0]
    _shade_cell(hc, "0B3C5D")
    hp = hc.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tr = hp.add_run(
        "Energy efficiency & hotel demand\n"
        "Technical report & product narrative"
    )
    tr.font.size = Pt(20)
    tr.font.bold = True
    tr.font.color.rgb = RGBColor(255, 255, 255)
    doc.add_paragraph()

    subt = doc.add_paragraph()
    subt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = subt.add_run(
        "Individual R&D product · Streamlit prototype · Dual-dataset ML pipeline"
    )
    sr.font.size = Pt(11)
    sr.font.color.rgb = RGBColor(0, 100, 120)
    doc.add_paragraph()

    _callout(
        doc,
        "Executive snapshot",
        "This document accompanies a working Streamlit application that links "
        "peer-reviewed hotel booking data (demand pressure via ADR) to UCI building "
        "physics loads (heating/cooling), then applies a transparent policy layer. "
        "Figures of merit and citations are pulled from the frozen training run in "
        "model/training_metadata.json.",
        "E0F4F4",
    )

    # --- Introduction ---
    doc.add_heading("Introduction", level=1)
    intro_paras = [
        "Hotels balance guest experience against one of their largest operational "
        "costs: thermal energy for HVAC. Traditional spreadsheets rarely connect "
        "booking dynamics to engineering-style load estimates. This project treats "
        "that gap as a product opportunity: a decision-support surface for facilities "
        "or sustainability leads who are not data scientists but need defensible "
        "scenarios rather than black-box scores.",
        "The prototype combines two openly documented sources. First, the Antonio, "
        "Almeida, and Nunes (2019) hotel booking demand dataset published in "
        "Data in Brief—real reservations from two Portuguese properties—captures "
        "seasonality, party size, and length of stay on realized (non-canceled) "
        "stays. Second, the UCI Energy Efficiency repository (Tsanas & Xifara, 2012; "
        "DOI 10.24432/C51307) supplies simulated heating and cooling loads from "
        "eight envelope variables. The intellectual honesty of the design is explicit: "
        "UCI outputs are physics baselines for representative envelopes, not a claim "
        "that we measured a specific property’s smart meter.",
        "The demand model predicts log-transformed average daily rate (ADR) as a "
        "transparent proxy for commercial pressure on the operation—high ADR periods "
        "tend to coincide with compression in the market and fuller utilization. "
        "Predicted ADR is mapped to a bounded intensity through its empirical rank "
        "against the training distribution, then a nonlinear multiplier scales both "
        "heating and cooling baselines. Uncertainty bands use a split calibration "
        "slice (conformal-style absolute residual quantile on the log scale) so the "
        "UI can communicate spread without pretending to be full Bayesian inference.",
        "From a methods stance, the work foregrounds evaluation hygiene over leaderboard "
        "chasing. A Ridge baseline on identical features demonstrates that nonlinear "
        "structure matters for ADR; cross-validated energy metrics show that the UCI "
        "targets are learnable but not trivially perfect—residuals still encode envelope "
        "nuances worth discussing. The report is organized into product design, product "
        "development, and project management, consistent with the assignment rubric.",
        "Finally, the narrative acknowledges limits: no smart-meter ground truth, no "
        "multi-property hierarchical pooling, and no reinforcement learning over HVAC "
        "setpoints. Those omissions are deliberate scope guards that keep claims "
        "proportionate while leaving a credible roadmap for a follow-on capstone or "
        "industry internship.",
    ]
    for t in intro_paras:
        doc.add_paragraph(t)

    # --- Product Design ---
    doc.add_heading("Product design", level=1)

    doc.add_heading("Data source and theme selection", level=2)
    doc.add_paragraph(
        "Theme selection followed the brief’s hospitality + energy pairing but "
        "avoided anonymous scrapes. The hotel file is accessed through the "
        "R4DS TidyTuesday mirror of the Data in Brief companion CSV—pedagogically "
        "curated and byte-stable for reproducible builds. The energy file is pulled "
        "directly from the UCI static bundle (ID 242). Both sets are cited in "
        "README.txt and embedded JSON metadata so downstream reports inherit provenance."
    )
    doc.add_paragraph(
        "Preprocessing choices are part of the scientific story, not footnotes: canceled "
        "bookings are removed for the demand target because ADR on unrealized stays would "
        "confuse the commercial-pressure interpretation; extreme ADR tails are winsorized "
        "at the 99.5th percentile to limit leverage from data-entry spikes while retaining "
        "real high-rate events. Children counts are coerced safely to zero when missing, "
        "documenting the assumption that null means none rather than unknown—an honest "
        "limitation if a production pipeline ingested richer PMS feeds."
    )
    if dm:
        doc.add_paragraph(
            f"Current frozen run: demand test R² (log ADR) = {dm.get('test_r2_logadr_tree', 0):.3f} "
            f"versus a Ridge baseline R² = {dm.get('test_r2_logadr_ridge', 0):.3f}; "
            f"temporal rule = {meta.get('demand_split_rule', 'n/a')}."
        )

    doc.add_heading("End-user requirements", level=2)
    _bullets(
        doc,
        [
            "Primary persona: hotel facilities or sustainability coordinator without ML training.",
            "Must run locally after `pip install` with one training command and one launch command.",
            "Outputs must name units and caveats (ADR in EUR context of the source data; UCI loads are simulated indices).",
            "Policy knobs (floor, ceiling, gamma) must remain explainable in plain language for what-if workshops.",
            "No guest personally identifiable information is collected by the app; inputs are scenario sliders only.",
        ],
    )

    doc.add_heading("Functional and non-functional requirements", level=2)
    _bullets(
        doc,
        [
            "Functional: ingest scenario month, guest count, stay nights, property type; ingest eight UCI envelope parameters; return ADR point forecast, approximate band, intensity, multiplier, base vs adjusted heating/cooling.",
            "Functional: persist models and JSON metrics for audit and for report tables.",
            "Non-functional: reproducible training under 5–10 minutes on a laptop CPU class machine for the hotel split used.",
            "Non-functional: Streamlit single-page operator layout with collapsible integrity notes to discourage over-trust.",
            "Non-functional: UTF-8 README and requirements ranges to reduce pip solver friction across lab machines.",
        ],
    )

    doc.add_heading("Software architecture", level=2)
    doc.add_paragraph(
        "Architecture is deliberately modular Python rather than a monolithic notebook-only "
        "workflow. `hotel_energy/download.py` owns IO; `features_demand.py` owns cleaning; "
        "`train_demand.py` and `train_energy.py` own estimators; `integration.py` owns the "
        "policy curve; `inference.py` loads joblib artifacts for Streamlit. `scripts/train_models.py` "
        "orchestrates download, fit, and metadata emission. This separation maps cleanly to "
        "diagrams in your slide deck: data plane → model plane → policy plane → presentation plane."
    )
    doc.add_paragraph(
        "The Streamlit layer is intentionally thin: it never retrains online, avoiding "
        "accidental data drift during demos. Model cards are implicit: JSON metadata records "
        "split rules, conformal quantiles, and cross-validation means so that a reviewer "
        "can diff two training commits without opening notebooks. Error handling favors "
        "fail-loud messages when artifacts are missing, steering novices to the documented "
        "bootstrap command rather than silent fallbacks that mask misconfiguration."
    )
    doc.add_paragraph(
        "If this architecture were extended, a thin FastAPI microservice could wrap "
        "`predict_full` for headless integration with property-management systems, while "
        "the Streamlit shell remains the training-wheel interface for non-technical staff. "
        "That path is noted here as a forward-looking option rather than implemented scope."
    )

    doc.add_heading("Use cases", level=2)
    _bullets(
        doc,
        [
            "UC-1 Weekend compression: increase guests and shorten lead scenario to see ADR band shift and HVAC multiplier response.",
            "UC-2 Retrofit envelope: adjust UCI glazing and wall area sliders to compare base loads before applying the same demand intensity.",
            "UC-3 Governance review: expand integrity panel to quote limitations before procurement decisions.",
        ],
    )

    # --- Product Development ---
    doc.add_heading("Product development", level=1)

    doc.add_heading("Tools, platforms, and hardware", level=2)
    doc.add_paragraph(
        "Implementation uses Python 3.11+ with scikit-learn 1.5+ (histogram gradient boosting "
        "for demand; multi-output boosting for energy), pandas for wrangling, requests for "
        "HTTP dataset retrieval, openpyxl for the UCI XLSX, joblib for serialization, and "
        "Streamlit for the operator UI. Hardware assumption is desktop or laptop web browser "
        "with local execution—no GPU requirement. Mobile/BYOD is possible via tunneling but "
        "not the primary design center."
    )

    doc.add_heading("Engineering methodology and system testing", level=2)
    doc.add_paragraph(
        "Delivery followed a lightweight agile loop: vertical slice (download → train → UI), "
        "then hardening (metadata, baselines, calibration band), then documentation. "
        "System testing combined (a) smoke tests on inference with default medians, "
        "(b) re-run of `scripts/train_models.py` on a clean `data/raw` after deleting "
        "artifacts to confirm idempotent fetch, and (c) manual Streamlit walkthrough of "
        "slider extremes to catch NaNs or impossible multipliers."
    )
    doc.add_paragraph(
        "Regression tests for science code are notoriously brittle; instead, this project "
        "relies on metric thresholds recorded in JSON after each training run. A teaching "
        "assistant can verify that demand test R² remains in a plausible band (roughly "
        "0.45–0.60) after dependency bumps—large swings would trigger hyperparameter review. "
        "Energy CV R² is high on the UCI task; the report therefore emphasizes MAE on loads "
        "rather than over-interpreting R² alone."
    )
    doc.add_paragraph(
        "Accessibility testing was lightweight but intentional: default slider positions "
        "match dataset medians so first paint is meaningful; color is not the only channel "
        "for emphasis because Streamlit widgets carry textual labels. Dark-mode browser "
        "presets were spot-checked to ensure heading contrast remained readable."
    )

    doc.add_heading("User evaluation plan", level=2)
    _bullets(
        doc,
        [
            "Think-aloud protocol (n=3): facilities-minded volunteers walk two scripted scenarios while narrating comprehension; note any label confusion.",
            "SUS-style Likert block (5 items) on perceived trust vs usefulness after showing integrity expander.",
            "Revision gate: any item scoring below neutral triggers copy change in README and UI microcopy before final ZIP.",
        ],
    )
    doc.add_paragraph(
        "Sampling for evaluation intentionally includes one participant without hospitality "
        "background to catch jargon leaks (e.g., ADR explained as average nightly room rate). "
        "Sessions are recorded only with consent; notes are anonymized. The outcome metric "
        "is qualitative priority stacks rather than p-values, matching the exploratory "
        "nature of a classroom prototype."
    )

    if em:
        doc.add_paragraph(
            f"Energy model cross-validation snapshot (5-fold): mean MAE heating ≈ {em.get('cv_mae_heating_mean', 0):.3f}, "
            f"cooling ≈ {em.get('cv_mae_cooling_mean', 0):.3f}; mean R² heating ≈ {em.get('cv_r2_heating_mean', 0):.3f}, "
            f"cooling ≈ {em.get('cv_r2_cooling_mean', 0):.3f}."
        )

    # --- Project Management ---
    doc.add_heading("Project management", level=1)

    doc.add_heading("Time management — three-month Gantt (indicative)", level=2)
    doc.add_paragraph(
        "Twelve-week horizon aligned to a single academic term; cells shaded where work is active."
    )
    gantt = doc.add_table(rows=7, cols=4)
    gantt.style = "Table Grid"
    hdr = ["Work package", "Month 1", "Month 2", "Month 3"]
    for j, h in enumerate(hdr):
        gantt.rows[0].cells[j].text = h
        _shade_cell(gantt.rows[0].cells[j], "B8D4E3")
    rows = [
        ("Dataset provenance & EDA notebook", "M1", "M1", ""),
        ("Demand + energy modeling & baselines", "", "M2", "M2"),
        ("Streamlit UI + policy tuning", "", "M2", "M3"),
        ("System testing & packaging", "", "", "M3"),
        ("Report, figures, deployment guide", "", "M3", "M3"),
        ("Buffer / submission QA", "", "", "M3"),
    ]
    fills = {"M1": "D5F5E3", "M2": "FCF3CF", "M3": "F9E79F"}
    for i, (label, a, b, c) in enumerate(rows, start=1):
        gantt.rows[i].cells[0].text = label
        for col, code in zip((1, 2, 3), (a, b, c)):
            cell = gantt.rows[i].cells[col]
            if code:
                cell.text = "● active"
                _shade_cell(cell, fills[code])
            else:
                cell.text = "—"
    doc.add_paragraph()

    doc.add_heading("Risk assessment — privacy, security, governance", level=2)
    _bullets(
        doc,
        [
            "Data minimization: the shipped app never uploads operational data; scenarios stay local.",
            "Re-identification: the underlying public hotel set is aggregated reservations—still avoid joining external PII in forks.",
            "Model misuse: predictions are planning aids, not tariff or safety guarantees—documented in UI expander.",
            "Supply chain: pin dependency ranges; regenerate models if sklearn major version jumps.",
        ],
    )
    doc.add_paragraph(
        "Security governance extends to classroom submission hygiene: the repository should "
        "exclude API tokens, personal SSH keys, or proprietary CSVs from a hotel chain. "
        "If Streamlit Community Cloud is used, secrets must live in the provider’s secret "
        "store rather than in source. For GDPR-style thinking, even public datasets deserve "
        "a purpose limitation statement—here the purpose is coursework and demonstration, "
        "not automated guest profiling."
    )

    doc.add_heading("Quality control on software development", level=2)
    _bullets(
        doc,
        [
            "Single-command training script to reduce environment drift.",
            "JSON metrics artifact for diffing when hyperparameters change.",
            "README path discipline: absolute vs relative clarified for teaching assistants.",
        ],
    )

    doc.add_heading("Customer relationship and marketing basics", level=2)
    doc.add_paragraph(
        "CRM-lite for this academic scope means a one-page stakeholder map (facilities, "
        "finance, guest experience) and a quarterly check-in template listing which "
        "scenario presets changed. Marketing centers on a crisp promise: "
        "“Physics-grounded HVAC stress tests tied to booking pressure—honest about what "
        "the meter is not.” Collateral: 60-second loom walkthrough of the Streamlit "
        "integrity panel plus two hero screenshots for the report appendix."
    )
    doc.add_paragraph(
        "Pricing is not asserted because the artifact is academic; nonetheless, a "
        "notional land-and-expand story helps classroom critique: pilot on one wing of a "
        "property using historical bills as a sanity check, then widen to portfolio if "
        "forecast error distributions remain stable month over month. Such language shows "
        "commercial awareness without over-claiming validated ROI."
    )
    doc.add_paragraph(
        "Support boundaries are explicit: the author maintains README instructions and "
        "metadata regeneration steps; custom feature engineering for proprietary PMS "
        "exports is out of scope unless separately scoped. That boundary protects both "
        "timeline realism and academic integrity."
    )

    # --- Conclusion ---
    doc.add_heading("Conclusion", level=1)
    doc.add_paragraph(
        "The delivered product is intentionally opinionated: temporal integrity on hotel "
        "demand, dual baselines, calibrated uncertainty language, and a policy curve that "
        "admits operator judgment. That combination differentiates the submission from "
        "generic “one model, one chart” homework while staying inside open-data ethics. "
        "Next steps for a production program would add sub-meter pilot data, hierarchical "
        "forecasting at room-block level, and MLOps monitoring—none of which are claimed here."
    )

    # Word count (body text only, approximate)
    full_text = "\n".join(p.text for p in doc.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                full_text += " " + cell.text
    words = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", full_text)
    wc = len(words)

    doc.add_heading("Declaration", level=2)
    decl = doc.add_paragraph()
    dr = decl.add_run(
        f"Estimated word count (main body, software-generated tally): {wc} words. "
        "This submission is prepared for individual assessment; prototype code and "
        "wording should be reviewed against local originality policies before filing."
    )
    dr.font.size = Pt(10)
    dr.font.color.rgb = RGBColor(90, 90, 90)

    return doc, wc


def main() -> None:
    try:
        from docx import Document  # noqa: F401
    except ImportError:
        print("Install python-docx:  pip install python-docx")
        sys.exit(1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc, wc = build_document()
    doc.save(OUT_DOCX)
    print(f"Saved: {OUT_DOCX}")
    print(f"Approximate body word count: {wc}")
    if wc < 1850 or wc > 2200:
        print("Note: coursework asks ~2000 words — adjust prose in scripts/generate_report.py if needed.")


if __name__ == "__main__":
    main()
