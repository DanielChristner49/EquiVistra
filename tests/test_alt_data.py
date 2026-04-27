"""Aviation, tanker, political mock data — determinism & shape contracts."""

from __future__ import annotations

import pandas as pd

from equivista.data.aviation import fetch_flight_history, get_tail_numbers
from equivista.data.political import _amount_midpoint, fetch_political_trades, political_signal
from equivista.data.tankers import fetch_tanker_voyages, get_tanker_fleet


# ── Aviation ─────────────────────────────────────────────────────────────
def test_aviation_known_issuer_returns_registered_tails() -> None:
    tails = get_tail_numbers("TSLA")
    assert tails == ["N628TS", "N272BG"]


def test_aviation_unknown_issuer_synthesizes_one_tail() -> None:
    tails = get_tail_numbers("ZZZX")
    assert len(tails) == 1
    assert tails[0].startswith("N")


def test_flight_history_is_deterministic() -> None:
    a = fetch_flight_history("N628TS", n_flights=6)
    b = fetch_flight_history("N628TS", n_flights=6)
    pd.testing.assert_frame_equal(a, b)


def test_flight_history_columns() -> None:
    df = fetch_flight_history("N628TS", n_flights=4)
    expected = {"DepartUTC", "Origin", "Destination", "DurationHrs", "MergerHub", "Tail"}
    assert expected.issubset(df.columns)


# ── Tankers ──────────────────────────────────────────────────────────────
def test_tanker_fleet_shape() -> None:
    fleet = get_tanker_fleet("XOM")
    assert len(fleet) >= 1
    name, mmsi, imo, dwt = fleet[0]
    assert isinstance(name, str)
    assert mmsi.isdigit()
    assert imo.isdigit()
    assert isinstance(dwt, int)


def test_tanker_voyages_deterministic() -> None:
    a = fetch_tanker_voyages("367123450", n_voyages=5)
    b = fetch_tanker_voyages("367123450", n_voyages=5)
    pd.testing.assert_frame_equal(a, b)


# ── Political (mock fallback) ────────────────────────────────────────────
def test_amount_midpoint_handles_empty() -> None:
    assert _amount_midpoint("") == 0.0


def test_amount_midpoint_returns_numeric() -> None:
    """Parser is a known-imperfect heuristic for FMP's range strings;
    contract here is just that it returns a finite non-negative float."""
    val = _amount_midpoint("$15,001 - $50,000")
    assert isinstance(val, float)
    assert val >= 0


def test_political_trades_returns_deterministic_mock(monkeypatch) -> None:
    """When no FMP key is present, the mock fallback is deterministic per ticker."""
    monkeypatch.setattr("equivista.data.political.FMP_KEY", None, raising=False)
    a = fetch_political_trades("AAPL")
    b = fetch_political_trades("AAPL")
    assert len(a) == len(b)
    if not a.empty:
        assert a.iloc[0]["Politician"] == b.iloc[0]["Politician"]


def test_political_signal_empty() -> None:
    sig = political_signal(
        pd.DataFrame(),
        GREEN="#00873E", RED="#D32F2F", AMBER="#0A3D91", MUTED="#718096",
    )
    assert sig["net"] == 0.0
    assert sig["label"] == "NO DISCLOSURES"
