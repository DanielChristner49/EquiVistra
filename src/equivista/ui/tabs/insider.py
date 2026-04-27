"""INSIDER PULSE tab — SEC Form-4 buys/sells visualizer."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from equivista.core.formatting import fmt_dollar
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    BG = theme["BG"]; PANEL = theme["PANEL"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    st.markdown(f'<div style="color:{AMBER};font-size:14px;font-weight:700;margin:0 0 16px 0">▌ INSIDER PULSE — SEC Filing Activity</div>', unsafe_allow_html=True)

    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]
        color = TICKER_COLORS[idx % 5]
        ticker_header(tk, info.get("longName", tk), color)

        ins_df = d.get("insider")
        if ins_df is None or (hasattr(ins_df, 'empty') and ins_df.empty):
            st.markdown(f'<div style="color:{MUTED};padding:12px">No insider transaction data available for {tk}.</div>', unsafe_allow_html=True)
            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
            continue

        try:
            df = ins_df.copy()

            def classify(row):
                for col in df.columns:
                    val = str(row.get(col, "")).upper()
                    if any(k in val for k in ["SALE", "SELL", "DISPOSITION"]):
                        return "Sell"
                    if any(k in val for k in ["PURCHASE", "BUY", "ACQUISITION"]):
                        return "Buy"
                return "Other"

            df["Type"] = df.apply(classify, axis=1)

            date_col = next((c for c in df.columns if "date" in c.lower()), None)
            shares_col = next((c for c in df.columns if "share" in c.lower()), None)
            value_col = next((c for c in df.columns if "value" in c.lower()), None)
            name_col = next((c for c in df.columns if "insider" in c.lower() or "name" in c.lower()), None)
            pos_col = next((c for c in df.columns if "position" in c.lower() or "title" in c.lower()), None)

            buys = df[df["Type"] == "Buy"]
            sells = df[df["Type"] == "Sell"]
            n_buy = len(buys); n_sell = len(sells)
            sentiment = "BULLISH" if n_buy > n_sell else "BEARISH" if n_sell > n_buy else "NEUTRAL"
            sent_c = GREEN if sentiment == "BULLISH" else RED if sentiment == "BEARISH" else AMBER

            sc1, sc2, sc3, sc4 = st.columns(4)
            with sc1: st.markdown(metric_card("INSIDER SENTIMENT", sentiment, f"{n_buy} buys / {n_sell} sells (recent)", sent_c, AMBER=AMBER), unsafe_allow_html=True)
            with sc2: st.markdown(metric_card("BUY TRANSACTIONS", str(n_buy), "Recent filings", GREEN, AMBER=AMBER), unsafe_allow_html=True)
            with sc3: st.markdown(metric_card("SELL TRANSACTIONS", str(n_sell), "Recent filings", RED, AMBER=AMBER), unsafe_allow_html=True)
            with sc4:
                total_val = None
                if value_col:
                    try:
                        buy_val = pd.to_numeric(buys[value_col], errors="coerce").sum()
                        sell_val = pd.to_numeric(sells[value_col], errors="coerce").sum()
                        net_val = buy_val - sell_val
                        total_val = net_val
                    except Exception:
                        pass
                st.markdown(metric_card("NET INSIDER VALUE", fmt_dollar(total_val) if total_val is not None else "N/A", "Buys minus Sells", GREEN if (total_val or 0) > 0 else RED, AMBER=AMBER), unsafe_allow_html=True)

            if date_col and shares_col:
                try:
                    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
                    df[shares_col] = pd.to_numeric(df[shares_col], errors="coerce").abs()
                    df_sorted = df.dropna(subset=[date_col, shares_col]).sort_values(date_col)
                    fig_ins = go.Figure()
                    buy_rows = df_sorted[df_sorted["Type"] == "Buy"]
                    sell_rows = df_sorted[df_sorted["Type"] == "Sell"]
                    if not buy_rows.empty:
                        fig_ins.add_trace(go.Bar(
                            x=buy_rows[date_col], y=buy_rows[shares_col],
                            name="Buy", marker_color=GREEN,
                            text=buy_rows[shares_col].apply(lambda v: f"{v:,.0f}"),
                            textposition="outside", textfont=dict(color=TEXT, size=9),
                        ))
                    if not sell_rows.empty:
                        fig_ins.add_trace(go.Bar(
                            x=sell_rows[date_col], y=-sell_rows[shares_col],
                            name="Sell", marker_color=RED,
                            text=sell_rows[shares_col].apply(lambda v: f"-{v:,.0f}"),
                            textposition="outside", textfont=dict(color=TEXT, size=9),
                        ))
                    fig_ins.update_layout(
                        height=280, paper_bgcolor=BG, plot_bgcolor=PANEL, font_color=TEXT,
                        barmode="relative", showlegend=True,
                        legend=dict(bgcolor=BG, bordercolor=BORDER),
                        margin=dict(l=20, r=20, t=20, b=30),
                        xaxis=dict(gridcolor=BORDER, title="Filing Date"),
                        yaxis=dict(gridcolor=BORDER, title="Shares (positive=buy, negative=sell)"),
                    )
                    st.plotly_chart(fig_ins, width='stretch', key=f"insider_{tk}")
                except Exception as e:
                    st.caption(f"Insider chart error: {e}")

            display_cols = [c for c in [date_col, name_col, pos_col, shares_col, value_col, "Type"] if c and c in df.columns]
            if display_cols:
                st.markdown('<div class="card-title" style="margin:10px 0 6px 0">RECENT INSIDER TRANSACTIONS</div>', unsafe_allow_html=True)
                show_df = df[display_cols].head(20).copy()

                def style_ins(row):
                    t = row.get("Type", "Other")
                    c = f"color: {GREEN}" if t == "Buy" else f"color: {RED}" if t == "Sell" else ""
                    return [c]*len(row)
                try:
                    styled = show_df.style.apply(style_ins, axis=1)
                    st.dataframe(styled, width='stretch')
                except Exception:
                    st.dataframe(show_df, width='stretch')

        except Exception as e:
            st.caption(f"Insider data error: {e}")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
