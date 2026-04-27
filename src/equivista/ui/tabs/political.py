"""POLITICAL tab — congressional STOCK-Act disclosures and net-flow timeline."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from equivista.core.formatting import fmt_dollar
from equivista.data.political import FMP_KEY, fetch_political_trades, political_signal
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    if FMP_KEY:
        st.markdown(
            f'<div class="card" style="border-color:{GREEN};">'
            f'<span style="color:{GREEN};font-size:11px;letter-spacing:2px;">'
            f'✓ FMP API KEY DETECTED  ·  LIVE STOCK ACT DISCLOSURES</span></div>',
            unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div class="card" style="border-color:{AMBER};">'
            f'<span style="color:{AMBER};font-size:11px;letter-spacing:2px;">'
            f'⚠ NO FMP_API_KEY SET  ·  USING DETERMINISTIC MOCK DATA  ·  '
            f'ADD KEY TO .streamlit/secrets.toml OR ENV TO GO LIVE</span></div>',
            unsafe_allow_html=True)

    for idx, (tk, d) in enumerate(all_data.items()):
        color = TICKER_COLORS[idx % 5]
        ticker_header(tk, "CONGRESSIONAL TRADING DISCLOSURES (STOCK ACT)", color)
        trades = fetch_political_trades(tk)
        sig = political_signal(trades, GREEN=GREEN, RED=RED, AMBER=AMBER, MUTED=MUTED)

        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("DISCLOSURES", str(len(trades)),
                             f"{trades['Politician'].nunique() if not trades.empty else 0} politicians", color, AMBER=AMBER)
        with c2: metric_card("NET FLOW", fmt_dollar(sig["net"]),
                             sig["label"], sig["color"], AMBER=AMBER)
        with c3: metric_card("BUY VOLUME", fmt_dollar(sig["buys"]), "midpoint of ranges", GREEN, AMBER=AMBER)
        with c4: metric_card("SELL VOLUME", fmt_dollar(sig["sells"]), "midpoint of ranges", RED, AMBER=AMBER)

        if trades.empty:
            st.caption("No congressional disclosures found for this ticker.")
            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
            continue

        trades = trades.copy()
        trades["LagDays"] = (trades["DisclosureDate"] - trades["TransactionDate"]).dt.days

        chart_col, table_col = st.columns([1, 1.3])
        with chart_col:
            ts = trades.sort_values("TransactionDate").copy()
            ts["Signed"] = np.where(ts["Type"].str.contains("Purchase", case=False, na=False),
                                    ts["AmountMid"], -ts["AmountMid"])
            ts["CumNet"] = ts["Signed"].cumsum()
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ts["TransactionDate"], y=ts["CumNet"],
                mode="lines+markers", name="Cumulative Net Flow ($)",
                line=dict(color=color, width=3),
                fill="tozeroy", fillcolor=f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.15)",
            ))
            buys_df = ts[ts["Signed"] > 0]
            sells_df = ts[ts["Signed"] < 0]
            fig.add_trace(go.Scatter(
                x=buys_df["TransactionDate"], y=buys_df["CumNet"],
                mode="markers", name="Purchase",
                marker=dict(color=GREEN, size=8, symbol="triangle-up"),
                hovertext=buys_df["Politician"], hoverinfo="text+x+y"))
            fig.add_trace(go.Scatter(
                x=sells_df["TransactionDate"], y=sells_df["CumNet"],
                mode="markers", name="Sale",
                marker=dict(color=RED, size=8, symbol="triangle-down"),
                hovertext=sells_df["Politician"], hoverinfo="text+x+y"))
            fig.update_layout(
                title=dict(text="CUMULATIVE NET FLOW  ·  POLITICIAN DOLLARS",
                           font=dict(color=color, size=12, family="JetBrains Mono")),
                paper_bgcolor=BG, plot_bgcolor=PANEL, height=380,
                font=dict(family="JetBrains Mono", color=TEXT, size=11),
                xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, title="Cum $"),
                legend=dict(bgcolor="rgba(0,0,0,0)"),
                margin=dict(l=40, r=20, t=50, b=40),
            )
            st.plotly_chart(fig, width='stretch', key=f"polflow_{tk}")

        with table_col:
            st.markdown('<div class="card-title">DISCLOSURE LEDGER</div>', unsafe_allow_html=True)
            view = trades.assign(
                TxDate=lambda x: x["TransactionDate"].dt.strftime("%Y-%m-%d"),
                Amount=lambda x: x["AmountMid"].map(fmt_dollar),
                Lag=lambda x: x["LagDays"].map(lambda v: f"{int(v)}d" if pd.notna(v) else "—"),
            )[["TxDate", "Politician", "Chamber", "Party", "Type", "Amount", "Lag", "Owner"]]

            def _hl_pol(row):
                bg = "rgba(0,135,62,0.08)" if "Purchase" in row["Type"] else "rgba(211,47,47,0.08)"
                clr = GREEN if "Purchase" in row["Type"] else RED
                return [f"background-color: {bg}; color: {clr};"] * len(row)

            st.dataframe(view.style.apply(_hl_pol, axis=1),
                         width='stretch', hide_index=True, height=380)

        if len(trades) >= 4:
            agg = (trades.assign(
                       Signed=np.where(trades["Type"].str.contains("Purchase", case=False, na=False),
                                       trades["AmountMid"], -trades["AmountMid"]))
                   .groupby(["Politician", "Chamber", "Party"], as_index=False)
                   .agg(Trades=("Signed", "size"),
                        NetFlow=("Signed", "sum"))
                   .sort_values("NetFlow", key=lambda s: s.abs(), ascending=False))
            agg["NetFlow$"] = agg["NetFlow"].map(fmt_dollar)
            st.markdown('<div class="card-title" style="margin-top:10px;">'
                        'TOP MOVERS (BY |NET FLOW|)</div>', unsafe_allow_html=True)
            st.dataframe(agg[["Politician", "Chamber", "Party", "Trades", "NetFlow$"]],
                         width='stretch', hide_index=True, height=200)

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
