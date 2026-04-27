"""PEER MATRIX tab — relative-value matrix + peer-radar + accrual screen."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from equivista.data.peers import build_rv_matrix, discover_peers, style_rv_matrix
from equivista.models.forensic_accrual import (
    detect_accrual_anomaly, generate_qoe, render_accrual_chart,
)
from equivista.ui.components import ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    CYAN = theme["CYAN"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    for idx, (tk, d) in enumerate(all_data.items()):
        color = TICKER_COLORS[idx % 5]
        peers = discover_peers(tk)
        ticker_header(tk, f"PEER INTELLIGENCE  ·  {' · '.join(peers)}", color)

        rv = build_rv_matrix(tk, peers)
        st.markdown(
            '<div class="card"><div class="card-title">RELATIVE VALUE MATRIX  ·  '
            'TOP QUARTILE GREEN  ·  BOTTOM QUARTILE RED</div>', unsafe_allow_html=True)
        st.dataframe(style_rv_matrix(rv, GREEN=GREEN, RED=RED, AMBER=AMBER, BORDER=BORDER),
                     width='stretch', height=240)
        st.markdown('</div>', unsafe_allow_html=True)

        radar_metrics = ["ROIC %", "Asset Turnover", "EV/EBITDA", "P/FCF", "Fwd P/E", "Altman Z"]
        norm = rv[radar_metrics].copy()
        for c in radar_metrics:
            col = norm[c]
            norm[c] = (col - col.min()) / (col.max() - col.min() + 1e-9)
        peer_med = norm.drop(index=tk, errors="ignore").median()
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=norm.loc[tk].tolist() + [norm.loc[tk].iloc[0]],
            theta=radar_metrics + [radar_metrics[0]], fill="toself",
            name=tk, line=dict(color=color, width=2),
            fillcolor=f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.18)"))
        fig.add_trace(go.Scatterpolar(
            r=peer_med.tolist() + [peer_med.iloc[0]],
            theta=radar_metrics + [radar_metrics[0]], fill="toself",
            name="Peer Median", line=dict(color=MUTED, dash="dot", width=1),
            fillcolor="rgba(0,0,0,0)"))
        fig.update_layout(
            polar=dict(bgcolor=PANEL,
                       angularaxis=dict(color=TEXT, tickfont=dict(size=10)),
                       radialaxis=dict(visible=True, range=[0, 1], color=MUTED, tickfont=dict(size=8))),
            paper_bgcolor=BG, font_color=TEXT, height=340,
            legend=dict(bgcolor=BG, bordercolor=BORDER, font=dict(size=10)),
            margin=dict(l=50, r=50, t=40, b=40),
            title=dict(text=f"{tk} vs PEER MEDIAN  ·  NORMALIZED FOOTPRINT",
                       font=dict(color=color, size=12, family="JetBrains Mono")))
        st.plotly_chart(fig, width='stretch', key=f"rv_radar_{tk}")

        qoe = generate_qoe(tk)
        breach_years = detect_accrual_anomaly(qoe)
        if breach_years:
            st.markdown(
                f'<div class="card" style="border-color:{RED};">'
                f'<span style="color:{RED};font-size:11px;letter-spacing:2px;">'
                f'⚠ ACCRUAL ANOMALY  ·  A/R GROWTH OUTPACED REVENUE BY &gt;15% IN: '
                f'{", ".join(map(str, breach_years))}</span></div>',
                unsafe_allow_html=True)
        else:
            st.markdown(
                f'<div class="card" style="border-color:{GREEN};">'
                f'<span style="color:{GREEN};font-size:11px;letter-spacing:2px;">'
                f'✓ NO ACCRUAL DIVERGENCE ABOVE 15% THRESHOLD</span></div>',
                unsafe_allow_html=True)
        st.plotly_chart(
            render_accrual_chart(qoe, breach_years, RED=RED, CYAN=CYAN, AMBER=AMBER,
                                  BG=BG, PANEL=PANEL, TEXT=TEXT, BORDER=BORDER),
            width='stretch', key=f"qoe_{tk}")
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
