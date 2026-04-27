"""Reusable card / score / header HTML widgets keyed off the theme palette."""

from __future__ import annotations

from typing import Optional

import streamlit as st

from equivista.core.formatting import color_score


def metric_card(label: str, value, sub: str = "", color: Optional[str] = None,
                *, AMBER: str) -> str:
    if color is None:
        color = AMBER
    return (f'<div class="card">'
            f'<div class="card-title">{label}</div>'
            f'<div class="card-value" style="color:{color}">{value}</div>'
            f'<div class="card-sub">{sub}</div></div>')


def score_card(label: str, val, good, bad, higher: bool = True, unit: str = "",
               dec: int = 2, *, MUTED: str, GREEN: str, RED: str, AMBER: str) -> str:
    if val is None:
        c, txt = MUTED, "N/A"
    else:
        c = color_score(val, good, bad, higher,
                        MUTED=MUTED, GREEN=GREEN, RED=RED, AMBER=AMBER)
        try:
            txt = f"{val:.{dec}f}{unit}"
        except Exception:
            txt = f"{val}{unit}"
    return (f'<div class="card">'
            f'<div class="card-title">{label}</div>'
            f'<div class="card-value" style="color:{c};font-size:26px">{txt}</div></div>')


def ticker_header(tk: str, name: str, color: str) -> None:
    st.markdown(
        f'<div style="color:{color};font-size:14px;font-weight:700;margin:18px 0 10px 0">'
        f'▌ {tk} — {name}</div>', unsafe_allow_html=True)
