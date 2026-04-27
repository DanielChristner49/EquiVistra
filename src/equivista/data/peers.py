"""Peer-set discovery and relative-value matrix (mock data)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from equivista.core.seed import _seed

PEER_MAP = {
    "TSLA": ["RIVN", "LCID", "F", "GM"],
    "RIVN": ["TSLA", "LCID", "F", "GM"],
    "LCID": ["TSLA", "RIVN", "F", "GM"],
    "F":    ["GM", "TSLA", "STLA", "TM"],
    "GM":   ["F", "TSLA", "STLA", "TM"],
    "AAPL": ["MSFT", "GOOGL", "META", "AMZN"],
    "MSFT": ["AAPL", "GOOGL", "ORCL", "CRM"],
    "GOOGL":["META", "MSFT", "AAPL", "AMZN"],
    "META": ["GOOGL", "SNAP", "PINS", "MSFT"],
    "AMZN": ["WMT", "COST", "TGT", "MSFT"],
    "NVDA": ["AMD", "INTC", "AVGO", "QCOM"],
    "AMD":  ["NVDA", "INTC", "AVGO", "QCOM"],
    "JPM":  ["BAC", "C", "WFC", "GS"],
    "BAC":  ["JPM", "C", "WFC", "USB"],
    "XOM":  ["CVX", "COP", "BP", "SHEL"],
    "JNJ":  ["PFE", "MRK", "ABBV", "LLY"],
    "WMT":  ["TGT", "COST", "AMZN", "KR"],
}


@st.cache_data(ttl=3600, show_spinner=False)
def discover_peers(ticker: str):
    """Auto-peer discovery. >>> PRODUCTION: Polygon /v3/reference/tickers."""
    return PEER_MAP.get(ticker.upper(), ["AAPL", "MSFT", "GOOGL", "AMZN"])


@st.cache_data(ttl=900, show_spinner=False)
def build_rv_matrix(primary: str, peers) -> pd.DataFrame:
    """Relative value matrix (mocked).
    >>> PRODUCTION: FMP /api/v3/key-metrics-ttm or Polygon financials."""
    rows = []
    for tkr in [primary] + [p for p in peers if p != primary]:
        rng = np.random.default_rng(_seed(tkr, "rv"))
        rows.append({
            "Ticker": tkr,
            "ROIC %":         float(rng.normal(11, 5)),
            "Asset Turnover": float(np.clip(rng.normal(0.85, 0.25), 0.15, 2.5)),
            "EV/EBITDA":      float(np.clip(rng.normal(13, 5), 3, 40)),
            "P/FCF":          float(np.clip(rng.normal(22, 8), 5, 80)),
            "Fwd P/E":        float(np.clip(rng.normal(20, 7), 4, 60)),
            "Altman Z":       float(np.clip(rng.normal(2.7, 1.1), 0.4, 7.5)),
            "NetDebt/EBITDA": float(np.clip(rng.normal(1.8, 1.4), -1.5, 6.5)),
        })
    return pd.DataFrame(rows).set_index("Ticker")


def style_rv_matrix(df: pd.DataFrame, *, GREEN: str, RED: str, AMBER: str, BORDER: str):
    """Top quartile = GREEN, bottom = RED (inverted for risk metrics)."""
    higher_better = ["ROIC %", "Asset Turnover", "Altman Z"]
    lower_better  = ["EV/EBITDA", "P/FCF", "Fwd P/E", "NetDebt/EBITDA"]

    def color_col(s, invert):
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        out = []
        for v in s:
            if pd.isna(v): out.append(""); continue
            top, bot = v >= q3, v <= q1
            if invert: top, bot = bot, top
            if top: out.append(f"background-color: rgba(0,135,62,0.10); color: {GREEN};")
            elif bot: out.append(f"background-color: rgba(211,47,47,0.10); color: {RED};")
            else: out.append("color: #2D3748;")
        return out

    sty = df.style.format("{:.2f}")
    for c in higher_better:
        if c in df.columns: sty = sty.apply(color_col, invert=False, subset=[c])
    for c in lower_better:
        if c in df.columns: sty = sty.apply(color_col, invert=True, subset=[c])
    sty = sty.set_table_styles([
        {"selector": "th", "props": [
            ("background-color", "#EDF1F5"), ("color", AMBER),
            ("font-family", "JetBrains Mono"), ("font-size", "10px"),
            ("letter-spacing", "0.12em"), ("text-transform", "uppercase"),
            ("border-bottom", f"1px solid {BORDER}"),
        ]},
        {"selector": "td", "props": [
            ("font-family", "JetBrains Mono"), ("font-size", "12px"),
            ("border-bottom", f"1px solid {BORDER}"),
        ]},
    ])
    return sty
