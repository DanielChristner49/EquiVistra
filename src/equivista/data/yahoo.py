"""Cached yfinance fetcher with curl_cffi Chrome impersonation."""

from __future__ import annotations

import streamlit as st
import yfinance as yf


@st.cache_resource(show_spinner=False)
def _yf_session():
    """curl_cffi session impersonating Chrome — bypasses Yahoo's bot blocks
    that yfinance 0.2.40+ runs into when called from inside Streamlit."""
    try:
        from curl_cffi import requests as cffi_requests
        return cffi_requests.Session(impersonate="chrome")
    except Exception:
        return None


def _is_empty_result(d: dict) -> bool:
    info = d.get("info") or {}
    inc = d.get("inc")
    bal = d.get("bal")
    has_info = bool(info) and any(k in info for k in ("symbol", "shortName", "longName", "regularMarketPrice"))
    has_stmt = (inc is not None and not inc.empty) or (bal is not None and not bal.empty)
    return not (has_info or has_stmt)


@st.cache_data(ttl=1800, show_spinner=False)
def _fetch_cached(ticker: str) -> dict:
    sess = _yf_session()
    try:
        t = yf.Ticker(ticker, session=sess) if sess is not None else yf.Ticker(ticker)
        insider = None
        try:
            insider = t.insider_transactions
        except Exception:
            pass
        return {
            "info":    t.info or {},
            "inc":     t.income_stmt,
            "bal":     t.balance_sheet,
            "cf":      t.cashflow,
            "hist":    t.history(period="10y", interval="1mo"),
            "insider": insider,
        }
    except Exception as e:
        return {"info": {}, "inc": None, "bal": None, "cf": None,
                "hist": None, "insider": None, "error": str(e)}


def fetch(ticker: str) -> dict:
    """Wrapper that bypasses cache when the cached result is empty
    (avoids the 'one rate-limit failure poisons the cache for 30 min' problem)."""
    d = _fetch_cached(ticker)
    if _is_empty_result(d):
        try:
            _fetch_cached.clear()
        except Exception:
            pass
        d = _fetch_cached(ticker)
    return d
