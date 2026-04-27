"""STRESS TEST tab — shared shock sliders and per-ticker scenario impact."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from equivista.core.formatting import fmt_dollar, fmt_pct
from equivista.models.stress import run_stress_test
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    st.markdown(f'<div style="color:{AMBER};font-size:14px;font-weight:700;margin:0 0 16px 0">▌ STRESS TEST LAB — Scenario Analysis Engine</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="color:{MUTED};font-size:11px;margin-bottom:16px">Adjust stress parameters below. Results update in real-time across all loaded tickers simultaneously.</div>', unsafe_allow_html=True)

    sp1, sp2, sp3 = st.columns([1, 1, 2])
    with sp1:
        rev_shock_pct = st.slider("Revenue Shock (%)", min_value=-50, max_value=0, value=-20, step=5,
                                  help="Simulate a revenue decline (e.g., -20 = 20% revenue drop)")
    with sp2:
        cost_shock_pct = st.slider("OpEx Shock (%)", min_value=0, max_value=40, value=10, step=5,
                                   help="Simulate a cost increase on COGS (e.g., 10 = 10% cost increase)")
    with sp3:
        st.markdown(f'<div class="card" style="margin-top:0">'
                    f'<div class="card-title">SCENARIO DEFINITION</div>'
                    f'<div style="color:{AMBER};font-size:13px;font-weight:700">'
                    f'Revenue {rev_shock_pct:+d}%  ·  Costs {cost_shock_pct:+d}%</div>'
                    f'<div style="color:{MUTED};font-size:11px;margin-top:4px">'
                    f'Simulates impact on EBIT, Net Income, Gross Margin, Altman Z-Score and Interest Coverage</div>'
                    f'</div>', unsafe_allow_html=True)

    rev_shock = rev_shock_pct / 100
    cost_shock = cost_shock_pct / 100

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]; m = d["metrics"]
        color = TICKER_COLORS[idx % 5]
        z_base = m.get("z")
        ticker_header(tk, info.get("longName", tk), color)

        st_data = run_stress_test(info, d["inc"], d["bal"], d["cf"], rev_shock, cost_shock)
        if st_data is None:
            st.caption("Insufficient data for stress test.")
            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
            continue

        c1, c2, c3, c4, c5 = st.columns(5)
        metrics_stress = [
            ("REVENUE", st_data["orig_rev"],  st_data["s_rev"],  fmt_dollar, GREEN, RED),
            ("GROSS MARGIN", st_data["orig_gm"],  st_data["s_gm"],  lambda v: fmt_pct(v), GREEN, RED),
            ("EBIT", st_data["orig_ebit"], st_data["s_ebit"], fmt_dollar, GREEN, RED),
            ("NET INCOME", st_data["orig_ni"],  st_data["s_ni"],  fmt_dollar, GREEN, RED),
            ("INT. COVERAGE", st_data["orig_cov"], st_data["s_cov"], lambda v: f"{v:.1f}x" if v else "N/A", GREEN, RED),
        ]
        for col, (label, orig, stressed, fmt_fn, gc, rc) in zip([c1, c2, c3, c4, c5], metrics_stress):
            with col:
                if orig is None or stressed is None:
                    st.markdown(metric_card(label, "N/A", "No data", MUTED, AMBER=AMBER), unsafe_allow_html=True)
                    continue
                orig_txt = fmt_fn(orig)
                stressed_txt = fmt_fn(stressed)
                delta_pct = (stressed - orig) / abs(orig) * 100 if orig != 0 else 0
                c = GREEN if delta_pct > 0 else RED
                arrow = "▲" if delta_pct > 0 else "▼"
                st.markdown(
                    f'<div class="card">'
                    f'<div class="card-title">{label}</div>'
                    f'<div style="color:{MUTED};font-size:11px">Base: {orig_txt}</div>'
                    f'<div class="card-value" style="color:{c};font-size:20px">{stressed_txt}</div>'
                    f'<div class="card-sub"><span style="color:{c}">{arrow} {abs(delta_pct):.1f}%</span> vs base</div>'
                    f'</div>', unsafe_allow_html=True)

        s_z = st_data.get("s_z")
        if z_base is not None and s_z is not None:
            zc_base = GREEN if z_base > 2.99 else RED if z_base < 1.81 else AMBER
            zc_stress = GREEN if s_z > 2.99 else RED if s_z < 1.81 else AMBER
            z_zone_base = "SAFE" if z_base > 2.99 else "DISTRESS" if z_base < 1.81 else "GREY"
            z_zone_stress = "SAFE" if s_z > 2.99 else "DISTRESS" if s_z < 1.81 else "GREY"
            try:
                fig_z = go.Figure()
                fig_z.add_trace(go.Bar(
                    x=["Base Z-Score", "Stressed Z-Score"],
                    y=[z_base, s_z],
                    marker_color=[zc_base, zc_stress],
                    text=[f"{z_base:.2f} ({z_zone_base})", f"{s_z:.2f} ({z_zone_stress})"],
                    textposition="outside", textfont=dict(color=TEXT, size=11),
                    width=0.4,
                ))
                fig_z.add_hline(y=2.99, line=dict(color=GREEN, dash="dot", width=1), annotation_text="Safe Zone (2.99)", annotation_font_color=GREEN)
                fig_z.add_hline(y=1.81, line=dict(color=RED, dash="dot", width=1), annotation_text="Distress Zone (1.81)", annotation_font_color=RED)
                fig_z.update_layout(height=240, paper_bgcolor=BG, plot_bgcolor=PANEL, font_color=TEXT,
                    margin=dict(l=20, r=20, t=20, b=20), showlegend=False,
                    xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, title="Altman Z-Score"))
                st.plotly_chart(fig_z, width='stretch', key=f"stress_z_{tk}")
            except Exception as e:
                st.caption(f"Chart error: {e}")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
