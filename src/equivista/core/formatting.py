"""Number/score formatters and color helpers."""

from __future__ import annotations

from typing import Optional


def fmt_pct(v: Optional[float], dec: int = 1) -> str:
    return f"{v:.{dec}f}%" if v is not None else "N/A"


def fmt_dollar(v: Optional[float]) -> str:
    if v is None:
        return "N/A"
    if abs(v) >= 1e12:
        return f"${v/1e12:.2f}T"
    if abs(v) >= 1e9:
        return f"${v/1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v/1e6:.2f}M"
    return f"${v:.2f}"


def fmt_x(v: Optional[float], dec: int = 1) -> str:
    return f"{v:.{dec}f}x" if v is not None else "N/A"


def color_score(val, good, bad, higher: bool, *, MUTED: str, GREEN: str, RED: str, AMBER: str) -> str:
    if val is None:
        return MUTED
    if higher:
        return GREEN if val >= good else RED if val <= bad else AMBER
    else:
        return GREEN if val <= good else RED if val >= bad else AMBER


def delta_arrow(orig, stressed, *, GREEN: str, RED: str) -> str:
    if orig is None or stressed is None or orig == 0:
        return ""
    pct = (stressed - orig) / abs(orig) * 100
    arrow = "▲" if pct > 0 else "▼"
    c = GREEN if pct > 0 else RED
    return f'<span style="color:{c}">{arrow} {abs(pct):.1f}%</span>'
