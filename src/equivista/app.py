"""EquiVista Ultra — Streamlit entry point. Run via ``streamlit run app.py``."""

from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="EquiVista Ultra", layout="wide", page_icon="▪")

from equivista.config.theme import build_palette, build_tokens, inject_css
from equivista.data.yahoo import fetch
from equivista.exporters.excel import build_excel
from equivista.exporters.pdf import build_pdf
from equivista.models.forensics import (
    calc_altman_z, calc_beneish_m, calc_piotroski, calc_sloan,
)
from equivista.models.stress import run_stress_test  # noqa: F401  (used inside tab)
from equivista.models.valuation import (
    calc_epv, calc_ev_ebitda, calc_reverse_dcf, calc_roic,
    calc_sensitivity, calc_wacc,
)
from equivista.ui import inputs as ui_inputs
from equivista.ui.sidebar import render_dark_toggle
from equivista.ui.tabs import (
    aviation, capital, forensics, insider, overview, peers, pitch,
    political, raw_data, sector, signals, stress, tankers, valuation,
)


def main() -> None:
    is_dark = render_dark_toggle()
    palette = build_palette(is_dark)
    tokens = build_tokens(is_dark)
    # Mirror the original app's behavior of overriding TEXT/MUTED/BORDER
    # from the rich token dict so the palette and CSS agree.
    palette["TEXT"] = tokens["text"]
    palette["MUTED"] = tokens["text_muted"]
    palette["BORDER"] = tokens["border"]
    inject_css(tokens)

    AMBER = palette["AMBER"]; MUTED = palette["MUTED"]

    # Header
    st.markdown(
        f'<div style="padding:18px 0 6px 0">'
        f'<span style="color:{AMBER};font-size:26px;font-weight:700;letter-spacing:4px">EQUIVISTA ULTRA</span>'
        f'<span style="color:{MUTED};font-size:11px;margin-left:20px;letter-spacing:3px">'
        f'INSTITUTIONAL RESEARCH MANAGEMENT SYSTEM  ·  2026</span></div>',
        unsafe_allow_html=True)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Ticker input row
    resolved, run_btn = ui_inputs.render(MUTED=MUTED)
    if not run_btn or not resolved:
        st.markdown(
            f'<div style="margin-top:90px;text-align:center;color:{MUTED}">'
            '<div style="font-size:52px">▪</div>'
            '<div style="font-size:12px;letter-spacing:4px;margin-top:10px">ENTER TICKERS ABOVE AND PRESS RUN</div>'
            '<div style="font-size:11px;margin-top:8px">'
            'Company names (Apple, Nvidia) or tickers (AAPL, NVDA) · Up to 5 simultaneous</div></div>',
            unsafe_allow_html=True)
        st.stop()

    # Fetch + Compute
    all_data: dict = {}
    with st.spinner("Fetching institutional data..."):
        for tk, _ in resolved[:5]:
            d = fetch(tk)
            info, inc, bal, cf = d["info"], d["inc"], d["bal"], d["cf"]
            z, z_det = calc_altman_z(info, bal, inc)
            m_v, m_det = calc_beneish_m(inc, bal, cf)
            sloan = calc_sloan(inc, bal, cf)
            f, f_det = calc_piotroski(info, inc, bal, cf)
            roic = calc_roic(info, inc, bal)
            wacc, ke, kd = calc_wacc(info, inc, bal)
            epv = calc_epv(info, inc, bal)
            implied_g = calc_reverse_dcf(info, inc, bal, cf)
            sens = calc_sensitivity(info, inc, bal, cf)
            ev_data = calc_ev_ebitda(info, inc, bal, cf)
            d["metrics"] = {
                "z": z, "z_det": z_det, "m": m_v, "m_det": m_det,
                "sloan": sloan, "f": f, "f_det": f_det,
                "roic": roic, "wacc": wacc, "ke": ke, "kd": kd,
                "epv": epv, "implied_g": implied_g, "sens": sens,
                "ev_ebitda_data": ev_data,
            }
            all_data[tk] = d

    # Export Row
    _, ec, pc = st.columns([3, 1, 1])
    with ec:
        try:
            st.download_button("⬇  EXCEL AUDIT MODEL", build_excel(all_data),
                               "equivista_audit.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               width='stretch')
        except Exception as e:
            st.caption(f"Excel error: {e}")
    with pc:
        try:
            pdf_b = build_pdf(all_data)
            if pdf_b:
                st.download_button("⬇  PDF TEAR SHEET", pdf_b, "equivista_tearsheet.pdf",
                                   "application/pdf", width='stretch')
            else:
                st.caption("pip install reportlab  to enable PDF")
        except Exception as e:
            st.caption(f"PDF error: {e}")

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Tabs
    tabs = st.tabs(["◈  OVERVIEW", "◈  FORENSICS", "◈  VALUATION LAB",
                    "◈  STRESS TEST", "◈  INSIDER PULSE",
                    "◈  CAPITAL", "◈  SECTOR BENCH", "◈  RAW DATA",
                    "◈  PEER MATRIX", "◈  AVIATION", "◈  TANKERS",
                    "◈  POLITICAL", "◈  SIGNALS", "◈  PITCH"])

    with tabs[0]:  overview.render(all_data, palette)
    with tabs[1]:  forensics.render(all_data, palette)
    with tabs[2]:  valuation.render(all_data, palette)
    with tabs[3]:  stress.render(all_data, palette)
    with tabs[4]:  insider.render(all_data, palette)
    with tabs[5]:  capital.render(all_data, palette)
    with tabs[6]:  sector.render(all_data, palette)
    with tabs[7]:  raw_data.render(all_data, palette)
    with tabs[8]:  peers.render(all_data, palette)
    with tabs[9]:  aviation.render(all_data, palette)
    with tabs[10]: tankers.render(all_data, palette)
    with tabs[11]: political.render(all_data, palette)
    with tabs[12]: signals.render(all_data, palette)
    with tabs[13]: pitch.render(all_data, palette)


main()
