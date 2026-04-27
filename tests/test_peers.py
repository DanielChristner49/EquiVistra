"""Peer discovery + relative-value matrix."""

from __future__ import annotations

import pandas as pd

from equivista.data.peers import build_rv_matrix, discover_peers


def test_discover_peers_known_ticker_returns_3plus() -> None:
    peers = discover_peers("TSLA")
    assert len(peers) >= 3
    assert "TSLA" not in peers


def test_discover_peers_unknown_falls_back_to_megacaps() -> None:
    peers = discover_peers("ZZZX")
    assert len(peers) >= 3


def test_rv_matrix_is_deterministic() -> None:
    """Same ticker → same RV matrix (seeded)."""
    a = build_rv_matrix("TSLA", discover_peers("TSLA"))
    b = build_rv_matrix("TSLA", discover_peers("TSLA"))
    pd.testing.assert_frame_equal(a, b)


def test_rv_matrix_has_required_columns() -> None:
    df = build_rv_matrix("AAPL", discover_peers("AAPL"))
    expected = {"ROIC %", "Asset Turnover", "EV/EBITDA", "P/FCF", "Fwd P/E", "Altman Z", "NetDebt/EBITDA"}
    assert expected.issubset(df.columns)


def test_rv_matrix_includes_primary_ticker() -> None:
    df = build_rv_matrix("AAPL", ["MSFT", "GOOGL"])
    assert "AAPL" in df.index
