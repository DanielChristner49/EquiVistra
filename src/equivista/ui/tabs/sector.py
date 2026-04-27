"""SECTOR BENCHMARKING tab — table of vs-sector deltas + per-ticker radars."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from equivista.config.sectors import SECTOR_BENCH, SECTOR_DEFAULT


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    st.markdown(f'<div style="color:{AMBER};font-size:14px;font-weight:700;margin:0 0 16px 0">▌ SECTOR BENCHMARKING</div>', unsafe_allow_html=True)

    bench_rows = []
    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]; m = d["metrics"]; ev = m.get("ev_ebitda_data", {})
        sec = info.get("sector") or "default"; bench = SECTOR_BENCH.get(sec, SECTOR_DEFAULT)
        pe = info.get("trailingPE"); roic = m.get("roic")
        roe = (info.get("returnOnEquity") or 0)*100; gm = (info.get("grossMargins") or 0)*100
        bench_rows.append({
            "Ticker": tk, "Sector": sec,
            "P/E": round(pe, 1) if pe else None,    "Sector P/E": bench["pe"],
            "P/E vs Sector": round(pe-bench["pe"], 1) if pe else None,
            "EV/EBITDA": ev.get("ev_ebitda"),      "Sector EV/EBITDA": bench.get("ev_ebitda"),
            "EV/EBITDA vs Sector": round((ev.get("ev_ebitda") or 0)-bench.get("ev_ebitda", 13), 1) if ev.get("ev_ebitda") else None,
            "ROIC %": roic,                         "Sector ROIC": bench["roic"],
            "ROIC vs Sector": round((roic or 0)-bench["roic"], 1) if roic else None,
            "ROE %": round(roe, 1),                  "Sector ROE": bench["roe"],
            "ROE vs Sector": round(roe-bench["roe"], 1),
            "GM %": round(gm, 1),                    "Sector GM": bench["gm"],
            "GM vs Sector": round(gm-bench["gm"], 1),
        })

    df_bench = pd.DataFrame(bench_rows)
    if not df_bench.empty:
        vs_cols = [c for c in df_bench.columns if "vs Sector" in c]

        def color_vs(val):
            if val is None or not isinstance(val, (int, float)): return ""
            return f"color: {GREEN}" if val > 0 else f"color: {RED}" if val < 0 else ""
        styled = df_bench.set_index("Ticker").style.apply(
            lambda col: col.map(color_vs) if col.name in vs_cols else col.map(lambda _: ""), axis=0)
        st.dataframe(styled, width='stretch')
        st.markdown(f'<div style="color:{MUTED};font-size:10px;margin-top:4px">Green=above sector avg | Red=below | Benchmarks reflect 2024-2025 sector medians</div>', unsafe_allow_html=True)

    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]; m = d["metrics"]
        color = TICKER_COLORS[idx % 5]; sec = info.get("sector") or "default"
        bench = SECTOR_BENCH.get(sec, SECTOR_DEFAULT)
        pe = info.get("trailingPE") or bench["pe"]
        roic = m.get("roic") or 0; roe = (info.get("returnOnEquity") or 0)*100
        gm = (info.get("grossMargins") or 0)*100
        ev_data = m.get("ev_ebitda_data", {}); ev_val = ev_data.get("ev_ebitda") or bench.get("ev_ebitda", 13)

        def norm(v, b): return min(100, max(0, (v/max(b, 0.01))*50))
        cats = ["P/E Effic.", "ROIC", "ROE", "Gross Margin", "EV/EBITDA"]
        vals_co = [norm(bench["pe"]/max(pe, 0.01), 1)*100, norm(roic, bench["roic"]),
                   norm(roe, bench["roe"]), norm(gm, bench["gm"]),
                   norm(bench.get("ev_ebitda", 13)/max(ev_val, 0.01), 1)*100]
        try:
            fig_r = go.Figure()
            fig_r.add_trace(go.Scatterpolar(r=vals_co+[vals_co[0]], theta=cats+[cats[0]],
                fill="toself", name=tk, line=dict(color=color, width=2), fillcolor="rgba(0,0,0,0.1)"))
            fig_r.add_trace(go.Scatterpolar(r=[50]*5+[50], theta=cats+[cats[0]],
                fill="toself", name="Sector Avg", line=dict(color=MUTED, dash="dot", width=1), fillcolor="rgba(0,0,0,0)"))
            fig_r.update_layout(
                polar=dict(bgcolor=PANEL, angularaxis=dict(color=TEXT, tickfont=dict(size=10)),
                           radialaxis=dict(visible=True, range=[0, 100], color=MUTED, tickfont=dict(size=8))),
                paper_bgcolor=BG, font_color=TEXT, height=300,
                legend=dict(bgcolor=BG, bordercolor=BORDER, font=dict(size=10)),
                margin=dict(l=50, r=50, t=50, b=50),
                title=dict(text=f"{tk} vs {sec} (50=sector avg)", font=dict(color=color, size=12)))
            st.plotly_chart(fig_r, width='stretch', key=f"radar_{tk}")
        except Exception as e:
            st.caption(f"Radar error: {e}")
