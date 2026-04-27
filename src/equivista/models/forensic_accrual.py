"""Quality-of-Earnings accrual divergence series + chart."""

from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from equivista.core.seed import _seed


@st.cache_data(ttl=3600, show_spinner=False)
def generate_qoe(ticker: str, years: int = 8) -> pd.DataFrame:
    """Quality-of-Earnings series with planted accrual divergences.
    >>> PRODUCTION: Alpha Vantage INCOME_STATEMENT + BALANCE_SHEET."""
    rng = np.random.default_rng(_seed(ticker, "qoe"))
    end = datetime.now().year - 1
    yrs = list(range(end - years + 1, end + 1))
    rev, ar, inv = 1000.0, 120.0, 200.0
    rows = []
    for y in yrs:
        rev_g = rng.normal(0.08, 0.06)
        anomaly = rng.random() < 0.30
        ar_g  = rev_g + (rng.uniform(0.18, 0.32) if anomaly else rng.normal(0.0, 0.04))
        inv_g = rev_g + (rng.uniform(0.10, 0.25) if anomaly else rng.normal(0.0, 0.05))
        rev *= (1 + rev_g); ar *= (1 + ar_g); inv *= (1 + inv_g)
        rows.append({"Year": y, "Revenue": rev, "AR": ar, "Inventory": inv,
                     "RevG": rev_g, "ARG": ar_g, "InvG": inv_g})
    return pd.DataFrame(rows)


def detect_accrual_anomaly(qoe, threshold=0.15):
    diff = qoe["ARG"] - qoe["RevG"]
    return list(qoe.loc[diff > threshold, "Year"])


def render_accrual_chart(qoe, breach_years, *, RED: str, CYAN: str, AMBER: str,
                         BG: str, PANEL: str, TEXT: str, BORDER: str):
    breach = bool(breach_years)
    border = RED if breach else CYAN
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=qoe["Year"], y=qoe["RevG"]*100, name="Revenue YoY",
                             mode="lines+markers", line=dict(color=CYAN, width=3)))
    fig.add_trace(go.Scatter(x=qoe["Year"], y=qoe["ARG"]*100, name="A/R YoY",
                             mode="lines+markers", line=dict(color=RED, width=3, dash="dot")))
    fig.add_trace(go.Scatter(x=qoe["Year"], y=qoe["InvG"]*100, name="Inventory YoY",
                             mode="lines+markers", line=dict(color=AMBER, width=2, dash="dash")))
    fig.update_layout(
        title=dict(text="QUALITY OF EARNINGS  ·  ACCRUAL DIVERGENCE",
                   font=dict(color=border, size=13, family="JetBrains Mono")),
        paper_bgcolor=BG, plot_bgcolor=PANEL,
        font=dict(family="JetBrains Mono", color=TEXT, size=11),
        xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, title="YoY Growth %"),
        legend=dict(bgcolor="rgba(0,0,0,0)"), height=380,
        margin=dict(l=40, r=20, t=50, b=40), hovermode="x unified",
    )
    if breach:
        fig.update_layout(shapes=[dict(type="rect", xref="paper", yref="paper",
                                       x0=0, y0=0, x1=1, y1=1,
                                       line=dict(color=RED, width=2))])
    return fig
