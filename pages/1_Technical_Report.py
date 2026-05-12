"""
Technical report viewer: embeds reports/Technical_Report_Visual.html (same deployment as the forecaster).
Generate or refresh the file from the project root:  python scripts/generate_html_report.py
"""

from __future__ import annotations

import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parents[1]
REPORT_HTML = ROOT / "reports" / "Technical_Report_Visual.html"


def _html_for_embed(full: str) -> str:
    """Strip outer html/head/body so st.html receives a safe fragment (styles + body content)."""
    styles: list[str] = []
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", full, flags=re.IGNORECASE | re.DOTALL):
        styles.append(m.group(1).strip())
    bm = re.search(r"<body[^>]*>(.*)</body>", full, flags=re.IGNORECASE | re.DOTALL)
    body = bm.group(1).strip() if bm else full
    parts: list[str] = []
    for s in styles:
        parts.append(f"<style>\n{s}\n</style>")
    parts.append(body)
    return "\n".join(parts)


def main() -> None:
    st.set_page_config(
        page_title="Technical report",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    hdr_l, hdr_r = st.columns([0.78, 0.22], vertical_alignment="bottom")
    with hdr_l:
        st.title("Technical report")
    with hdr_r:
        if st.button(
            "Forecaster",
            type="primary",
            use_container_width=True,
            key="back_to_forecaster",
            help="Return to the main sliders and metrics.",
        ):
            st.switch_page("app.py")
    st.caption("Written overview — design, results, and how the project was run.")
    st.divider()

    if not REPORT_HTML.exists():
        st.error(
            f"Missing `{REPORT_HTML.relative_to(ROOT)}`. From the project root run:\n\n"
            "`python scripts/generate_html_report.py`\n\n"
            "Then commit the HTML file so Streamlit Cloud can serve it with the app."
        )
        st.stop()

    raw = REPORT_HTML.read_text(encoding="utf-8")
    fragment = _html_for_embed(raw)

    if hasattr(st, "html"):
        st.html(fragment)
    else:
        components.html(raw, height=9600, scrolling=True)


if __name__ == "__main__":
    main()
