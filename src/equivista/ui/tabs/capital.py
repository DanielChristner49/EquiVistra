"""CAPITAL EFFICIENCY tab — ROIC vs WACC + shareholder yield + 10Y price."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    CYAN = theme["CYAN"]; PURPLE = theme["PURPLE"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    st.markdown(f'<div style="color:{AMBER};font-size:14px;font-weight:700;margin:0 0 16px 0">▌ ROIC vs WACC — VALUE CREATION SCORECARD</div>', unsafe_allow_html=True)

    tk_list, roic_list, wacc_list, spread_list = [], [], [], []
    for idx, (tk, d) in enumerate(all_data.items()):
        r = d["metrics"].get("roic"); w = d["metrics"].get("wacc")
        if r is not None and w is not None:
            tk_list.append(tk); roic_list.append(r); wacc_list.append(w); spread_list.append(round(r-w, 2))

    if tk_list:
        try:
            fig_rw = go.Figure()
            fig_rw.add_trace(go.Bar(name="ROIC", x=tk_list, y=roic_list,
                marker_color=[GREEN if r > w else RED for r, w in zip(roic_list, wacc_list)],
                text=[f"{v:.1f}%" for v in roic_list], textposition="outside",
                textfont=dict(color=TEXT, size=11)))
            fig_rw.add_trace(go.Scatter(name="WACC", x=tk_list, y=wacc_list,
                mode="markers+lines", marker=dict(size=10, color=AMBER, symbol="diamond"),
                line=dict(color=AMBER, dash="dot", width=2)))
            fig_rw.update_layout(height=300, paper_bgcolor=BG, plot_bgcolor=PANEL, font_color=TEXT,
                legend=dict(bgcolor=BG, bordercolor=BORDER), margin=dict(l=20, r=20, t=20, b=20),
                xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, title="% Return"))
            st.plotly_chart(fig_rw, width='stretch', key="roic_wacc_chart")
        except Exception as e:
            st.caption(f"Chart error: {e}")

        sp_cols = st.columns(len(tk_list))
        for i, (tk, sp) in enumerate(zip(tk_list, spread_list)):
            with sp_cols[i]:
                c = GREEN if sp > 0 else RED
                st.markdown(f'<div class="card"><div class="card-title">{tk} ROIC-WACC</div><div class="card-value" style="color:{c}">{sp:+.2f}%</div><div class="card-sub">{"VALUE CREATOR" if sp>0 else "VALUE DESTROYER"}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(f'<div style="color:{AMBER};font-size:14px;font-weight:700;margin:0 0 16px 0">▌ SHAREHOLDER YIELD & 10-YEAR PRICE HISTORY</div>', unsafe_allow_html=True)

    sy_cols = st.columns(max(len(all_data), 1))
    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]; hist = d.get("hist"); color = TICKER_COLORS[idx % 5]
        div_y = (info.get("dividendYield") or 0)*100
        buy_y = (info.get("buybackYield") or 0)*100
        total = div_y + buy_y
        with sy_cols[idx]:
            try:
                fig_p = go.Figure(go.Pie(
                    labels=["Dividend Yield", "Buyback Yield"],
                    values=[max(div_y, 0.001), max(buy_y, 0.001)],
                    hole=0.62, marker_colors=[CYAN, PURPLE],
                    textinfo="label+percent", textfont=dict(color=TEXT, size=9)))
                fig_p.update_layout(height=190, paper_bgcolor=BG, plot_bgcolor=PANEL, font_color=TEXT,
                    showlegend=False, margin=dict(l=10, r=10, t=30, b=10),
                    title=dict(text=f"{tk} Yield", font=dict(color=color, size=11)),
                    annotations=[dict(text=f"{total:.1f}%", x=0.5, y=0.5, font=dict(size=16, color=color), showarrow=False)])
                st.plotly_chart(fig_p, width='stretch', key=f"yield_{tk}")
            except Exception as e:
                st.caption(f"Yield error: {e}")
            if hist is not None and not hist.empty:
                try:
                    fig_h = go.Figure(go.Scatter(x=hist.index, y=hist["Close"], mode="lines",
                        line=dict(color=color, width=1.5)))
                    fig_h.update_layout(height=150, paper_bgcolor=BG, plot_bgcolor=PANEL, font_color=TEXT,
                        showlegend=False, margin=dict(l=20, r=10, t=10, b=20),
                        xaxis=dict(gridcolor=BORDER, tickfont=dict(size=8)),
                        yaxis=dict(gridcolor=BORDER, tickfont=dict(size=8)),
                        title=dict(text=f"{tk} 10Y", font=dict(color=MUTED, size=10)))
                    st.plotly_chart(fig_h, width='stretch', key=f"hist_{tk}")
                except Exception as e:
                    st.caption(f"History error: {e}")
