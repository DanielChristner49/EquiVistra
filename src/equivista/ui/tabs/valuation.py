"""VALUATION LAB tab — EPV, implied growth, WACC, sensitivity heatmap."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from equivista.core.formatting import fmt_pct
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]; m = d["metrics"]
        color = TICKER_COLORS[idx % 5]
        ticker_header(tk, "VALUATION LAB", color)

        price = info.get("currentPrice") or info.get("regularMarketPrice")
        epv = m.get("epv"); ig = m.get("implied_g"); wv = m.get("wacc"); kev = m.get("ke"); kdv = m.get("kd")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1: st.markdown(metric_card("CURRENT PRICE", f"${price:.2f}" if price else "N/A", "Market", color, AMBER=AMBER), unsafe_allow_html=True)
        with c2:
            epv_c = GREEN if epv and price and epv > price else RED
            diff = f"{((price-epv)/epv*100):+.1f}% vs EPV" if epv and price else ""
            st.markdown(metric_card("EPV / SHARE", f"${epv:.2f}" if epv else "N/A", diff, epv_c, AMBER=AMBER), unsafe_allow_html=True)
        with c3:
            ig_c = GREEN if ig and ig < 8 else RED if ig and ig > 20 else AMBER
            st.markdown(metric_card("IMPLIED GROWTH", fmt_pct(ig) if ig else "N/A", "Baked into price (Rev. DCF)", ig_c, AMBER=AMBER), unsafe_allow_html=True)
        with c4: st.markdown(metric_card("WACC", fmt_pct(wv), "Weighted Avg Cost of Capital", color, AMBER=AMBER), unsafe_allow_html=True)
        with c5: st.markdown(metric_card("Ke / Kd(AT)", f"{fmt_pct(kev)} / {fmt_pct(kdv)}", "Cost of Equity / After-Tax Debt", MUTED, AMBER=AMBER), unsafe_allow_html=True)

        sens = m.get("sens")
        if sens:
            st.markdown('<div class="card-title" style="margin:16px 0 6px 0">DCF SENSITIVITY MATRIX — Intrinsic Value Per Share ($) | Rows=Terminal Growth, Cols=Discount Rate</div>', unsafe_allow_html=True)
            try:
                mat = sens["matrix"]; rows_ = sens["rows"]; cols_ = sens["cols"]
                flat = [v for row in mat for v in row if v is not None]
                vmin = min(flat) if flat else 0; vmax = max(flat) if flat else 100
                fig_s = go.Figure(go.Heatmap(
                    z=mat, x=cols_, y=rows_,
                    colorscale=[[0, "#D32F2F"], [0.5, "#0A3D91"], [1, "#00873E"]],
                    zmin=vmin, zmax=vmax,
                    text=[[f"${v:.0f}" if v is not None else "N/A" for v in row] for row in mat],
                    texttemplate="%{text}", showscale=True,
                    colorbar=dict(tickfont=dict(color=TEXT), bgcolor=BG, thickness=12),
                ))
                fig_s.update_layout(height=280, paper_bgcolor=BG, plot_bgcolor=PANEL, font_color=TEXT,
                    margin=dict(l=90, r=40, t=20, b=50),
                    xaxis=dict(title="Discount Rate", gridcolor=BORDER, tickfont=dict(size=10)),
                    yaxis=dict(title="Terminal Growth", gridcolor=BORDER, tickfont=dict(size=10)))
                st.plotly_chart(fig_s, width='stretch', key=f"sens_{tk}")
                if price:
                    st.markdown(f'<div style="color:{MUTED};font-size:10px">Current price: ${price:.2f}. Green = intrinsic value above market (margin of safety). Red = overvalued vs model.</div>', unsafe_allow_html=True)
            except Exception as e:
                st.caption(f"Sensitivity error: {e}")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
