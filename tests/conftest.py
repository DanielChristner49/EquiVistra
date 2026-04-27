"""Shared fixtures for the EquiVista test suite."""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def rng() -> np.random.Generator:
    """Deterministic numpy RNG for reproducible test inputs."""
    return np.random.default_rng(seed=42)


@pytest.fixture
def empty_frame() -> pd.DataFrame:
    return pd.DataFrame()


@pytest.fixture
def sample_info() -> dict:
    """A minimal yfinance-shaped info dict for downstream model tests."""
    return {
        "symbol": "TEST",
        "shortName": "Test Co.",
        "regularMarketPrice": 100.0,
        "marketCap": 10_000_000_000,
        "sharesOutstanding": 100_000_000,
        "totalDebt": 2_000_000_000,
        "totalCash": 1_000_000_000,
        "beta": 1.1,
        "trailingPE": 20.0,
        "forwardPE": 18.0,
        "sector": "Technology",
    }


@pytest.fixture
def disable_streamlit_cache(monkeypatch) -> Iterator[None]:
    """Bypass `@st.cache_data` decorators for cleaner unit tests."""
    import streamlit as st

    monkeypatch.setattr(st, "cache_data", lambda *a, **k: (lambda fn: fn))
    monkeypatch.setattr(st, "cache_resource", lambda *a, **k: (lambda fn: fn))
    yield
