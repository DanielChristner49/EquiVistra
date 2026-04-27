"""Formatting helpers."""

from __future__ import annotations

import pytest

from equivista.core.formatting import (
    color_score,
    delta_arrow,
    fmt_dollar,
    fmt_pct,
    fmt_x,
)


# ── fmt_dollar ────────────────────────────────────────────────────────────
def test_fmt_dollar_handles_none() -> None:
    assert fmt_dollar(None) == "N/A"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (3_980_000_000_000, "$3.98T"),
        (271_000_000_000, "$271.00B"),
        (5_000_000, "$5.00M"),
        (1234.5, "$1234.50"),
        (-2_500_000, "$-2.50M"),
    ],
)
def test_fmt_dollar_scales(value: float, expected: str) -> None:
    assert fmt_dollar(value) == expected


# ── fmt_pct / fmt_x ───────────────────────────────────────────────────────
def test_fmt_pct_none() -> None:
    assert fmt_pct(None) == "N/A"


def test_fmt_pct_default_precision() -> None:
    assert fmt_pct(12.345) == "12.3%"


def test_fmt_pct_custom_precision() -> None:
    assert fmt_pct(12.345, dec=2) == "12.35%"


def test_fmt_x_none() -> None:
    assert fmt_x(None) == "N/A"


def test_fmt_x_default() -> None:
    assert fmt_x(13.456) == "13.5x"


# ── color_score / delta_arrow ─────────────────────────────────────────────
PALETTE = dict(MUTED="#999999", GREEN="#00873E", RED="#D32F2F", AMBER="#0A3D91")


def test_color_score_higher_is_better() -> None:
    assert color_score(20, 15, 5, True, **PALETTE) != color_score(
        2, 15, 5, True, **PALETTE
    )


def test_color_score_none_returns_neutral() -> None:
    # Should not crash and should return a string color
    result = color_score(None, 15, 5, True, **PALETTE)
    assert isinstance(result, str)


def test_delta_arrow_up_and_down() -> None:
    up = delta_arrow(100, 110, GREEN="#00873E", RED="#D32F2F")
    down = delta_arrow(100, 90, GREEN="#00873E", RED="#D32F2F")
    assert up != down
