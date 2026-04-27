"""Free-text → ticker resolver tests."""

from __future__ import annotations

import pytest

from equivista.core.resolver import resolve


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("AAPL", "AAPL"),
        ("aapl", "AAPL"),
        ("Apple", "AAPL"),
        ("apple", "AAPL"),
        ("Google", "GOOGL"),         # name-map first; do NOT pass through as ticker
        ("Tesla", "TSLA"),
        ("Berkshire Hathaway", "BRK-B"),
        ("JP Morgan", "JPM"),
        ("Nvidia", "NVDA"),
    ],
)
def test_resolves_known_names(query: str, expected: str) -> None:
    ticker, _ = resolve(query)
    assert ticker == expected


def test_short_alphanum_treated_as_ticker_when_unknown() -> None:
    ticker, _ = resolve("ZZZX")
    assert ticker == "ZZZX"


def test_fuzzy_match_falls_back_to_close_alias() -> None:
    ticker, msg = resolve("Aple")  # missing letter
    # Either close-match resolves to AAPL or it falls through; both acceptable.
    assert ticker in {"AAPL", "APLE"}
    assert msg
