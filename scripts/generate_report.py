#!/usr/bin/env python3
"""
Build the Word (.docx) technical report (headings, coloured callouts, Gantt table, word count).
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

# Microsoft 365 / Office 2021+ default UI family (replaces Calibri). Older installs may substitute.
DOC_FONT = "Aptos"


def _shade_cell(cell, hex_fill: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def _cell_margins(cell, twips: int = 200) -> None:
    """Padding inside a table cell (twips; 360 ≈ 0.25 in)."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for tag in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(twips))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _document_layout(doc) -> None:
    from docx.shared import Cm

    sec = doc.sections[0]
    sec.top_margin = Cm(2.3)
    sec.bottom_margin = Cm(2.3)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)


def _body_style(doc) -> None:
    from docx.shared import Pt, RGBColor

    try:
        n = doc.styles["Normal"]
        n.font.name = DOC_FONT
        n.font.size = Pt(11)
        n.font.color.rgb = RGBColor(35, 45, 55)
        pf = n.paragraph_format
        pf.line_spacing = 1.18
        pf.space_after = Pt(5)
    except KeyError:
        pass
    for style_name in ("List Bullet", "List Paragraph"):
        try:
            doc.styles[style_name].font.name = DOC_FONT
        except KeyError:
            pass


def _style_headings(doc) -> None:
    from docx.shared import Pt, RGBColor

    palette = {
        0: RGBColor(12, 28, 48),
        1: RGBColor(0, 105, 125),
        2: RGBColor(165, 95, 30),
        3: RGBColor(55, 72, 95),
    }
    for level in (1, 2, 3):
        try:
            st = doc.styles[f"Heading {level}"]
            st.font.color.rgb = palette[level]
            st.font.bold = True
            st.font.name = DOC_FONT
            pf = st.paragraph_format
            pf.keep_with_next = True
            if level == 1:
                st.font.size = Pt(20)
                pf.space_before = Pt(18)
                pf.space_after = Pt(10)
            elif level == 2:
                st.font.size = Pt(13)
                pf.space_before = Pt(14)
                pf.space_after = Pt(4)
            else:
                st.font.size = Pt(11)
                pf.space_before = Pt(10)
                pf.space_after = Pt(3)
        except KeyError:
            pass
    try:
        t = doc.styles["Title"]
        t.font.color.rgb = palette[0]
        t.font.size = Pt(28)
        t.font.bold = True
        t.font.name = DOC_FONT
    except KeyError:
        pass


def _callout(doc, title: str, body: str, fill: str = "E8F6F8") -> None:
    from docx.shared import Pt, RGBColor

    t = doc.add_table(rows=1, cols=1)
    t.autofit = True
    cell = t.rows[0].cells[0]
    _shade_cell(cell, fill)
    _cell_margins(cell, 240)
    p0 = cell.paragraphs[0]
    r0 = p0.add_run(title + "\n")
    r0.bold = True
    r0.font.name = DOC_FONT
    r0.font.size = Pt(11)
    r0.font.color.rgb = RGBColor(12, 40, 65)
    r1 = p0.add_run(body)
    r1.font.name = DOC_FONT
    r1.font.size = Pt(10)
    doc.add_paragraph()


def _metrics_block(doc, dm: dict, em: dict) -> None:
    """Two-column KPI strip after the summary callout."""
    if not dm and not em:
        return
    from docx.shared import Pt, RGBColor

    t = doc.add_table(rows=2, cols=2)
    t.style = "Table Grid"
    titles = ("Hotel demand (2017 holdout)", "Building energy (UCI, 5-fold CV)")
    for cell, title in zip(t.rows[0].cells, titles):
        cell.text = ""
        _shade_cell(cell, "0E4A5C")
        _cell_margins(cell, 180)
        p = cell.paragraphs[0]
        r = p.add_run(title)
        r.bold = True
        r.font.name = DOC_FONT
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)

    left = ""
    if dm:
        left = (
            f"Tree R² (log ADR): {dm.get('test_r2_logadr_tree', 0):.4f}    "
            f"Ridge R²: {dm.get('test_r2_logadr_ridge', 0):.4f}\n"
            f"Test MAE (log): {dm.get('test_mae_logadr_tree', 0):.4f}    "
            f"Cal. q90 residual: {dm.get('conformal_abs_residual_q90_log', 0):.4f}\n"
            f"Rows — train {dm.get('n_train', '—')}, cal {dm.get('n_cal', '—')}, test {dm.get('n_test', '—')}"
        )
    right = ""
    if em:
        right = (
            f"MAE heating / cooling: {em.get('cv_mae_heating_mean', 0):.4f} / {em.get('cv_mae_cooling_mean', 0):.4f}\n"
            f"Mean R² heating / cooling: {em.get('cv_r2_heating_mean', 0):.4f} / {em.get('cv_r2_cooling_mean', 0):.4f}\n"
            f"Samples: {em.get('n_samples', '—')}"
        )
    for cell, txt, fill in (
        (t.rows[1].cells[0], left or "—", "F4FAFB"),
        (t.rows[1].cells[1], right or "—", "FFFBF5"),
    ):
        cell.text = ""
        _shade_cell(cell, fill)
        _cell_margins(cell, 200)
        p = cell.paragraphs[0]
        r = p.add_run(txt)
        r.font.name = DOC_FONT
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(35, 48, 62)
    doc.add_paragraph()


def _accent_strip(doc) -> None:
    """Thin gold bar under the cover block."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    row = doc.add_table(rows=1, cols=1).rows[0]
    _shade_cell(row.cells[0], "C9A227")
    row.cells[0].text = ""
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    tr_h = OxmlElement("w:trHeight")
    tr_h.set(qn("w:val"), "280")
    tr_h.set(qn("w:hRule"), "exact")
    trPr.append(tr_h)


def _bullets(doc, items: list[str]) -> None:
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def _load_meta() -> dict:
    if not META_PATH.exists():
        return {}
    return json.loads(META_PATH.read_text(encoding="utf-8"))


def _load_project_info() -> dict:
    p = ROOT / "project_info.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def build_document() -> tuple[object, int]:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, RGBColor

    meta = _load_meta()
    proj = _load_project_info()
    dm = meta.get("demand_metrics", {})
    em = meta.get("energy_metrics", {})

    doc = Document()
    _document_layout(doc)
    _body_style(doc)
    _style_headings(doc)

    # --- Cover band (table mimics colored hero strip) ---
    hero = doc.add_table(rows=1, cols=1)
    hc = hero.rows[0].cells[0]
    _shade_cell(hc, "081E30")
    _cell_margins(hc, 420)
    hp = hc.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tr = hp.add_run(
        "Energy efficiency & hotel demand\n"
        "Technical report"
    )
    tr.font.name = DOC_FONT
    tr.font.size = Pt(22)
    tr.font.bold = True
    tr.font.color.rgb = RGBColor(255, 255, 255)
    doc.add_paragraph()

    subt = doc.add_paragraph()
    subt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = subt.add_run(
        "Hotel demand and building energy · Streamlit · UCI + booking data"
    )
    sr.font.name = DOC_FONT
    sr.font.size = Pt(11)
    sr.font.color.rgb = RGBColor(0, 100, 120)
    doc.add_paragraph()

    _accent_strip(doc)
    doc.add_paragraph()

    _callout(
        doc,
        "Summary",
        "The Streamlit app links the Antonio et al. (2019) hotel booking file (ADR as a "
        "demand signal) to the UCI Energy Efficiency heating/cooling targets, then scales "
        "loads with a simple policy curve. Numbers in the report match "
        "model/training_metadata.json from the last training run on this machine.",
        "E0F4F4",
    )

    _metrics_block(doc, dm, em)

    # --- Introduction ---
    doc.add_heading("Introduction", level=1)
    intro_paras = [
        "Hotels spend a lot on HVAC. Booking data and rough load numbers usually sit in "
        "different places, so this work builds a small Streamlit tool for facilities or "
        "sustainability staff who are not ML experts but want simple what-if numbers they "
        "can explain in a meeting.",
        "Two public datasets are used. Antonio, Almeida, and Nunes (2019), in Data in Brief, "
        "publish hotel reservations for two Portuguese hotels (city and resort). After "
        "dropping cancellations, ADR and stay patterns describe realised stays. Tsanas and "
        "Xifara (2012), archived on UCI (DOI 10.24432/C51307), give simulated heating and "
        "cooling loads from eight building variables. The report states plainly that those "
        "UCI values are simulation outputs for generic envelopes, not readings from a real "
        "meter on a named building.",
        "The demand side model predicts log(1+ADR) as a simple pressure signal. The rank "
        "of predicted ADR inside the training-year ADR list is turned into a 0–1 intensity, "
        "and the policy curve scales heating and cooling. Wide bands on ADR come from the "
        "90% absolute residual on the log scale on a held-out calibration slice—they are "
        "meant as a rough guide, not a full uncertainty model.",
        "A Ridge model on the same inputs sets a baseline so the report can show that a "
        "tree model adds value on the 2017 holdout. Energy scores come from 5-fold CV on "
        "UCI. The three main sections follow the module hand-in: design, development, and "
        "project management.",
        "What is not done here: no on-site meter data, no multi-hotel hierarchy, and no "
        "control of real HVAC hardware—those would be later work if the idea continued "
        "after the module.",
    ]
    for t in intro_paras:
        doc.add_paragraph(t)

    # --- Product Design ---
    doc.add_heading("Product design", level=1)

    doc.add_heading("Data source and theme selection", level=2)
    doc.add_paragraph(
        "The brief asked for hospitality plus energy. The hotel CSV comes from the same "
        "public file used in TidyTuesday (the Data in Brief companion). The energy table "
        "is the official UCI zip (dataset 242). Citations sit in README.md and the JSON "
        "next to the models."
    )
    doc.add_paragraph(
        "Cancellations are removed before modelling ADR. Very large ADR values above the "
        "99.5th percentile are cut so a few bad rows do not dominate. Missing child counts "
        "are filled with zero; in a real PMS export that field might need a different rule."
    )
    if dm:
        doc.add_paragraph(
            f"Latest training run on this checkout: demand test R² (log ADR) = {dm.get('test_r2_logadr_tree', 0):.3f} "
            f"versus Ridge R² = {dm.get('test_r2_logadr_ridge', 0):.3f}; "
            f"split = {meta.get('demand_split_rule', 'n/a')}."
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
            "Functional: take month, guest count, stay nights, property type, and eight UCI envelope fields as inputs; return ADR forecast, band, intensity, multiplier, and base vs adjusted heating/cooling.",
            "Functional: save models and JSON metrics next to the code for the hand-in.",
            "Non-functional: training should finish on a normal laptop CPU in a few minutes for the splits used.",
            "Non-functional: Streamlit stays on one page with an expander that lists model limits.",
            "Non-functional: README.md and requirements.txt use UTF-8 so the project opens on different lab PCs.",
        ],
    )

    doc.add_heading("Software architecture", level=2)
    doc.add_paragraph(
        "Code is split into small modules instead of one giant notebook. "
        "`hotel_energy/download.py` fetches files; `features_demand.py` cleans the hotel "
        "table; `train_demand.py` and `train_energy.py` fit the models; `integration.py` "
        "holds the multiplier; `inference.py` loads the saved models for Streamlit. "
        "`scripts/train_models.py` downloads data, trains both models, and writes "
        "training_metadata.json."
    )
    doc.add_paragraph(
        "The app does not retrain when someone moves a slider; it only loads joblib files. "
        "If the files are missing it shows an error that tells you to run the training "
        "script. JSON next to the models stores split rules and CV numbers so you can "
        "compare two runs without digging through notebooks."
    )
    doc.add_paragraph(
        "A possible later step—not built here—would be a small REST service around the "
        "same predict function if a hotel system ever needed machine-to-machine calls."
    )

    doc.add_heading("Use cases", level=2)
    _bullets(
        doc,
        [
            "UC-1: raise guest count and watch ADR band and load multiplier move.",
            "UC-2: change wall area or glazing sliders to compare envelope options before applying demand scaling.",
            "UC-3: read the limitation notes in the app before treating numbers as procurement facts.",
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
        "Work moved in short loops: first get data, train, and show a page; then add the "
        "baseline model, the calibration band, and the README.md. Tests were: run predict on "
        "defaults, delete the model folder and run training again to check downloads still "
        "work, and drag every Streamlit slider to see that nothing crashes."
    )
    doc.add_paragraph(
        "Automated unit tests around random forests are fragile, so the main check is to "
        "look at the JSON metrics after each retrain. If demand R² on 2017 jumps far "
        "outside a normal band after a library upgrade, the settings need another look. "
        "Energy R² on UCI is high; the write-up leans on MAE on heat and cool instead of "
        "only R²."
    )
    doc.add_paragraph(
        "Sliders default to dataset medians so the first screen looks sensible. Labels are "
        "written out so the page still makes sense without colour alone."
    )

    doc.add_heading("User evaluation plan", level=2)
    _bullets(
        doc,
        [
            "Think-aloud protocol (n=3): facilities-minded volunteers walk two scripted scenarios while narrating comprehension; note any label confusion.",
            "Short questionnaire (five Likert items) on trust and usefulness after reading the limitation notes.",
            "Revision gate: any item scoring below neutral triggers copy change in README.md and UI microcopy before final ZIP.",
        ],
    )
    doc.add_paragraph(
        "One tester should not work in hotels so jargon (e.g. ADR) is explained in plain English. "
        "Recorded sessions need consent. Results are informal notes, not formal statistics."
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
        _shade_cell(gantt.rows[0].cells[j], "9BC4D9")
        _cell_margins(gantt.rows[0].cells[j], 120)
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
        _cell_margins(gantt.rows[i].cells[0], 100)
        for col, code in zip((1, 2, 3), (a, b, c)):
            cell = gantt.rows[i].cells[col]
            if code:
                cell.text = "● active"
                _shade_cell(cell, fills[code])
            else:
                cell.text = "—"
            _cell_margins(cell, 100)
    doc.add_paragraph()

    doc.add_heading("Risk assessment — privacy, security, governance", level=2)
    _bullets(
        doc,
        [
            "Data minimization: the shipped app never uploads operational data; scenarios stay local.",
            "Re-identification: the underlying public hotel set is aggregated reservations—still avoid joining external PII in forks.",
            "Model misuse: predictions are planning aids, not tariff or safety guarantees—documented in UI expander.",
            "Supply chain: keep dependency versions sensible; after a big scikit-learn jump, retrain and read the JSON again.",
        ],
    )
    doc.add_paragraph(
        "Do not put API keys or private hotel exports in Git. If the app is on Streamlit "
        "Cloud, secrets belong in the host UI, not in the repo. Public data here is only "
        "used for the module demo, not for live guest profiling."
    )

    doc.add_heading("Quality control on software development", level=2)
    _bullets(
        doc,
        [
            "One command trains everything to cut setup drift.",
            "JSON metrics file to compare numbers before and after a change.",
            "README.md says to run commands from the project root.",
        ],
    )

    doc.add_heading("Customer relationship and marketing basics", level=2)
    doc.add_paragraph(
        "Stakeholders named in the map are facilities, finance, and guest experience. "
        "The pitch line kept simple: booking pressure plus envelope sliders give rough load "
        "stress numbers, and the meter on site would still be needed for real savings work. "
        "Demo material can be two screenshots and a short screen capture of the limitation panel."
    )
    deploy_url = str(proj.get("streamlit_app_url", "")).strip()
    if deploy_url:
        doc.add_paragraph(
            f"The app is also on Streamlit Community Cloud: {deploy_url}. "
            "It should match the local run apart from cold start delay on the free tier."
        )
    doc.add_paragraph(
        "No price or ROI is claimed; the story is only that a pilot wing could be compared "
        "to bills before rolling anything out wider."
    )
    doc.add_paragraph(
        "README.md lists how to train and run; wiring a live PMS feed is out of scope for the module."
    )

    # --- Conclusion ---
    doc.add_heading("Conclusion", level=1)
    doc.add_paragraph(
        "The stack is a 2017 holdout on demand, a Ridge baseline, hand-set bands on ADR, "
        "and a manual policy curve on loads. That is enough for a clear module hand-in "
        "on open data. Further work would need real meter data and a proper ops plan in industry."
    )

    # Word count (body text only, approximate)
    full_text = "\n".join(p.text for p in doc.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                full_text += " " + cell.text
    words = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", full_text)
    wc = len(words)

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


if __name__ == "__main__":
    main()
