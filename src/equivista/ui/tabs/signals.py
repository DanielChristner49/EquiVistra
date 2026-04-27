"""SIGNALS tab — cross-stream correlation timeline + ranked event cards."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from equivista.core.formatting import fmt_dollar
from equivista.data.aviation import fetch_flight_history, get_tail_numbers
from equivista.data.peers import discover_peers
from equivista.data.political import fetch_political_trades
from equivista.data.tankers import (
    TANKER_REGISTRY, fetch_tanker_voyages, get_tanker_fleet,
)
from equivista.models.correlation import _build_correlations
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    BLUE = theme["BLUE"]; CYAN = theme["CYAN"]; PURPLE = theme["PURPLE"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    pcol1, pcol2, pcol3 = st.columns(3)
    with pcol1:
        win_days = st.slider("CORRELATION WINDOW (DAYS)", 1, 30, 7, key="sig_win")
    with pcol2:
        min_trade_size = st.slider("MIN TRADE SIZE ($K)", 15, 1000, 50, key="sig_min")
    with pcol3:
        peer_lookahead = st.checkbox("INCLUDE PEER FLIGHTS (M&A target proxy)",
                                     value=True, key="sig_peer")

    for idx, (tk, d) in enumerate(all_data.items()):
        color = TICKER_COLORS[idx % 5]
        ticker_header(tk, "CROSS-STREAM SIGNAL CORRELATION", color)

        pol = fetch_political_trades(tk)
        own_tails = get_tail_numbers(tk)
        own_flights = pd.concat(
            [fetch_flight_history(t, n_flights=12) for t in own_tails],
            ignore_index=True)
        if peer_lookahead:
            peer_flights = []
            for peer in discover_peers(tk):
                for pt in get_tail_numbers(peer):
                    peer_flights.append(fetch_flight_history(pt, n_flights=12))
            if peer_flights:
                pf = pd.concat(peer_flights, ignore_index=True)
                pf["Tail"] = pf["Tail"] + " (peer)"
                own_flights = pd.concat([own_flights, pf], ignore_index=True)

        own_voyages = pd.DataFrame()
        if tk.upper() in TANKER_REGISTRY:
            fleet = get_tanker_fleet(tk)
            own_voyages = pd.concat(
                [fetch_tanker_voyages(m, n_voyages=10) for _, m, _, _ in fleet],
                ignore_index=True)

        corr = _build_correlations(tk, pol, own_flights, own_voyages,
                                   win_days, float(min_trade_size),
                                   RED=RED, AMBER=AMBER, BLUE=BLUE, MUTED=MUTED)

        smoking = int((corr["Score"] >= 70).sum()) if not corr.empty else 0
        strong = int(((corr["Score"] >= 45) & (corr["Score"] < 70)).sum()) if not corr.empty else 0
        watch = int(((corr["Score"] >= 25) & (corr["Score"] < 45)).sum()) if not corr.empty else 0

        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("CORRELATIONS", str(len(corr)),
                             f"window ±{win_days}d", color, AMBER=AMBER)
        with c2: metric_card("SMOKING GUNS", str(smoking),
                             "score ≥ 70", RED if smoking else MUTED, AMBER=AMBER)
        with c3: metric_card("STRONG SIGNALS", str(strong),
                             "score 45-70", AMBER if strong else MUTED, AMBER=AMBER)
        with c4: metric_card("WORTH WATCHING", str(watch),
                             "score 25-45", BLUE if watch else MUTED, AMBER=AMBER)

        if corr.empty:
            st.markdown(
                '<div class="card"><div class="card-title">NO CORRELATIONS FOUND</div>'
                '<div style="color:rgba(232,232,238,0.6);font-size:12px;">'
                'No politician trades above the size threshold within window. '
                'Try lowering the trade-size threshold or widening the window.</div></div>',
                unsafe_allow_html=True)
            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
            continue

        all_events = []
        for _, p in pol.iterrows():
            if pd.notna(p["TransactionDate"]):
                all_events.append({
                    "Date": p["TransactionDate"], "Stream": "POLITICAL",
                    "Y": 3, "Size": min(40, np.log10(max(p["AmountMid"], 1)) * 4),
                    "Color": GREEN if "Purchase" in p["Type"] else RED,
                    "Label": f"{p['Politician']} {p['Type']} {fmt_dollar(p['AmountMid'])}",
                })
        for _, f in own_flights.iterrows():
            all_events.append({
                "Date": f["DepartUTC"], "Stream": "AVIATION",
                "Y": 2, "Size": 14 if f["MergerHub"] else 8,
                "Color": PURPLE if f["MergerHub"] else BLUE,
                "Label": f"Jet {f['Origin']} → {f['Destination']}",
            })
        for _, v in own_voyages.iterrows():
            all_events.append({
                "Date": v["DepartUTC"], "Stream": "TANKER",
                "Y": 1, "Size": 12 if v["HighInterest"] else 6,
                "Color": PURPLE if v["HighInterest"] else CYAN,
                "Label": f"Tanker {v['Origin']} → {v['Destination']}",
            })
        ev_df = pd.DataFrame(all_events)
        fig = go.Figure()
        if not ev_df.empty:
            for stream in ev_df["Stream"].unique():
                sub = ev_df[ev_df["Stream"] == stream]
                fig.add_trace(go.Scatter(
                    x=sub["Date"], y=sub["Y"], mode="markers",
                    marker=dict(color=sub["Color"], size=sub["Size"],
                                line=dict(color="rgba(255,255,255,0.4)", width=1)),
                    name=stream, text=sub["Label"], hovertemplate="%{text}<br>%{x}<extra></extra>",
                ))
            for _, c in corr.iterrows():
                if c["Score"] >= 70:
                    fig.add_vline(x=c["Anchor"], line=dict(color=RED, width=1, dash="dot"),
                                  opacity=0.6)
        fig.update_layout(
            title=dict(text="EVENT TIMELINE  ·  POLITICAL ▲ ▼  ·  JET ◆  ·  TANKER ●",
                       font=dict(color=color, size=12, family="JetBrains Mono")),
            paper_bgcolor=BG, plot_bgcolor=PANEL, height=260,
            font=dict(family="JetBrains Mono", color=TEXT, size=10),
            yaxis=dict(tickvals=[1, 2, 3], ticktext=["TANKER", "JET", "POLITICAL"],
                       gridcolor=BORDER, range=[0.5, 3.5]),
            xaxis=dict(gridcolor=BORDER),
            margin=dict(l=70, r=20, t=50, b=30),
            legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.18),
        )
        st.plotly_chart(fig, width='stretch', key=f"sig_tl_{tk}")

        st.markdown(
            '<div class="card-title" style="margin-top:6px;">'
            'RANKED CORRELATIONS  ·  HIGHEST SCORE FIRST</div>',
            unsafe_allow_html=True)
        for _, c in corr.iterrows():
            ev_html = "".join(
                f'<div style="padding:5px 0;border-bottom:1px solid rgba(255,255,255,0.06);'
                f'font-size:12px;color:{TEXT};">▪  {e}</div>' for e in c["Evidence"])
            st.markdown(
                f'<div class="card" style="border-color:{c["Color"]};">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;'
                f'margin-bottom:8px;">'
                f'<span style="color:{c["Color"]};font-size:12px;letter-spacing:0.18em;'
                f'font-weight:700;">{c["Tier"]}  ·  SCORE {c["Score"]:.0f}/100</span>'
                f'<span style="color:rgba(232,232,238,0.5);font-size:10px;'
                f'letter-spacing:0.15em;">SOURCES: {c["Sources"]}</span>'
                f'</div>{ev_html}</div>',
                unsafe_allow_html=True)

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
