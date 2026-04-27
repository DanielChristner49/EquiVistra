"""FORENSICS tab — Altman/Beneish/Sloan/Piotroski cards + Beneish bar chart."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from equivista.ui.components import score_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]; CARD = theme["CARD"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]; m = d["metrics"]
        color = TICKER_COLORS[idx % 5]
        ticker_header(tk, "FORENSIC HEALTH AUDIT", color)

        z_val = m.get("z"); m_val = m.get("m"); sl_val = m.get("sloan"); f_val = m.get("f")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            zc = GREEN if z_val and z_val > 2.99 else RED if z_val and z_val < 1.81 else AMBER
            zt = "SAFE ZONE" if z_val and z_val > 2.99 else "DISTRESS" if z_val and z_val < 1.81 else "GREY ZONE"
            st.markdown(score_card("ALTMAN Z-SCORE", z_val, 2.99, 1.81, True,
                                   MUTED=MUTED, GREEN=GREEN, RED=RED, AMBER=AMBER), unsafe_allow_html=True)
            st.markdown(f'<div style="color:{zc};font-size:10px;text-align:center;margin-top:-6px">{zt} | Safe>2.99 | Grey 1.81-2.99 | Distress<1.81</div>', unsafe_allow_html=True)
        with c2:
            mc = RED if m_val and m_val > -1.78 else AMBER if m_val and m_val > -2.22 else GREEN
            ml = "MANIPULATOR" if m_val and m_val > -1.78 else "RISK ZONE" if m_val and m_val > -2.22 else "CLEAN"
            st.markdown(score_card("BENEISH M-SCORE", m_val, -2.22, -1.78, False, "", 3,
                                   MUTED=MUTED, GREEN=GREEN, RED=RED, AMBER=AMBER), unsafe_allow_html=True)
            st.markdown(f'<div style="color:{mc};font-size:10px;text-align:center;margin-top:-6px">{ml} | Clean<-2.22 | Risk zone | Fraud>-1.78</div>', unsafe_allow_html=True)
        with c3:
            sc = GREEN if sl_val and sl_val < -0.05 else RED if sl_val and sl_val > 0.1 else AMBER
            sl = "HIGH QUALITY" if sl_val and sl_val < -0.05 else "ACCRUAL RISK" if sl_val and sl_val > 0.1 else "NEUTRAL"
            st.markdown(score_card("SLOAN RATIO", sl_val, -0.05, 0.10, False, "", 4,
                                   MUTED=MUTED, GREEN=GREEN, RED=RED, AMBER=AMBER), unsafe_allow_html=True)
            st.markdown(f'<div style="color:{sc};font-size:10px;text-align:center;margin-top:-6px">{sl} | Good<-0.05 | Risk>0.10</div>', unsafe_allow_html=True)
        with c4:
            fc = GREEN if f_val and f_val >= 7 else RED if f_val is not None and f_val < 4 else AMBER
            fl = "STRONG" if f_val and f_val >= 7 else "WEAK" if f_val is not None and f_val < 4 else "NEUTRAL"
            st.markdown(score_card("PIOTROSKI F", f_val, 7, 3, True, "/9", 0,
                                   MUTED=MUTED, GREEN=GREEN, RED=RED, AMBER=AMBER), unsafe_allow_html=True)
            st.markdown(f'<div style="color:{fc};font-size:10px;text-align:center;margin-top:-6px">{fl} | Strong≥7 | Neutral 4-6 | Weak<4</div>', unsafe_allow_html=True)

        f_det = m.get("f_det") or {}
        if f_det:
            st.markdown('<div class="card-title" style="margin:14px 0 6px 0">PIOTROSKI SIGNAL BREAKDOWN</div>', unsafe_allow_html=True)
            sc_ = st.columns(len(f_det))
            for (sig, val), col in zip(f_det.items(), sc_):
                with col:
                    c = GREEN if val == 1 else RED
                    st.markdown(f'<div style="text-align:center;padding:8px 4px;border:1px solid {BORDER};border-radius:8px;background:{CARD}"><div style="font-size:9px;color:{MUTED};margin-bottom:4px">{sig}</div><div style="color:{c};font-size:20px;font-weight:700">{"✓" if val==1 else "✗"}</div></div>', unsafe_allow_html=True)

        m_det = m.get("m_det") or {}
        if m_det:
            st.markdown('<div class="card-title" style="margin:14px 0 6px 0">BENEISH COMPONENT BREAKDOWN</div>', unsafe_allow_html=True)
            try:
                fig_m = go.Figure(go.Bar(
                    x=list(m_det.keys()), y=list(m_det.values()),
                    marker_color=[RED if v > 1.0 else GREEN for v in m_det.values()],
                    text=[f"{v:.3f}" for v in m_det.values()],
                    textposition="outside", textfont=dict(color=TEXT, size=10),
                ))
                fig_m.update_layout(height=220, paper_bgcolor=BG, plot_bgcolor=PANEL,
                    font_color=TEXT, showlegend=False, margin=dict(l=20, r=20, t=20, b=30),
                    xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, title="Value"))
                st.plotly_chart(fig_m, width='stretch', key=f"ben_{tk}")
                st.markdown(f'<div style="color:{MUTED};font-size:10px">Components >1.0 (red) increase manipulation probability. TATA (Accruals) and DSRI (Receivables) are the most predictive signals.</div>', unsafe_allow_html=True)
            except Exception as e:
                st.caption(f"Chart error: {e}")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
