"""Congressional STOCK-Act trade fetcher (FMP) with deterministic mock fallback."""

from __future__ import annotations

import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import requests
import streamlit as st

from equivista.core.seed import _seed

try:
    FMP_KEY = st.secrets.get("FMP_API_KEY")  # ~/.streamlit/secrets.toml
except Exception:
    FMP_KEY = None
FMP_KEY = FMP_KEY or os.environ.get("FMP_API_KEY")

MOCK_POLITICIANS = [
    ("Nancy Pelosi",       "House",  "D", "CA"),
    ("Dan Crenshaw",       "House",  "R", "TX"),
    ("Josh Gottheimer",    "House",  "D", "NJ"),
    ("Michael McCaul",     "House",  "R", "TX"),
    ("Ro Khanna",          "House",  "D", "CA"),
    ("Marjorie Taylor Greene", "House", "R", "GA"),
    ("Tommy Tuberville",   "Senate", "R", "AL"),
    ("Sheldon Whitehouse", "Senate", "D", "RI"),
    ("Ron Wyden",          "Senate", "D", "OR"),
    ("Rick Scott",         "Senate", "R", "FL"),
    ("Shelley Moore Capito","Senate","R", "WV"),
    ("Markwayne Mullin",   "Senate", "R", "OK"),
]
AMOUNT_BUCKETS = [
    ("$1,001 - $15,000",    8000),
    ("$15,001 - $50,000",   32000),
    ("$50,001 - $100,000",  75000),
    ("$100,001 - $250,000", 175000),
    ("$250,001 - $500,000", 375000),
    ("$500,001 - $1,000,000", 750000),
    ("$1,000,001 - $5,000,000", 3000000),
]


def _amount_midpoint(rng_str: str) -> float:
    """Parse FMP-style range like '$15,001 - $50,000' → midpoint."""
    if not rng_str: return 0.0
    digits = "".join(c if c.isdigit() or c in "-." else " " for c in rng_str).split()
    nums = []
    for d in digits:
        try: nums.append(float(d.replace(",", "")))
        except Exception: pass
    if len(nums) >= 2: return (nums[0] + nums[1]) / 2
    if len(nums) == 1: return nums[0]
    return 0.0


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_political_trades(ticker: str) -> pd.DataFrame:
    """Return Senate + House disclosures for a ticker."""
    rows: list[dict] = []
    if FMP_KEY:
        try:
            for endpoint, chamber in [
                ("senate-trading",   "Senate"),
                ("senate-disclosure","House"),
            ]:
                r = requests.get(
                    f"https://financialmodelingprep.com/api/v4/{endpoint}",
                    params={"symbol": ticker, "apikey": FMP_KEY},
                    timeout=10,
                )
                if r.status_code != 200: continue
                for rec in r.json() or []:
                    rows.append({
                        "Politician": f"{rec.get('firstName','')} {rec.get('lastName','')}".strip(),
                        "Chamber":    chamber,
                        "Party":      rec.get("party", "?") or "?",
                        "State":      rec.get("district", "")[:2] if rec.get("district") else "",
                        "Type":       rec.get("type", ""),
                        "AmountRange": rec.get("amount", ""),
                        "AmountMid":   _amount_midpoint(rec.get("amount", "")),
                        "TransactionDate": pd.to_datetime(rec.get("transactionDate"), errors="coerce"),
                        "DisclosureDate":  pd.to_datetime(rec.get("disclosureDate"),  errors="coerce"),
                        "Owner":      rec.get("owner", ""),
                        "Link":       rec.get("link", ""),
                    })
            if rows: return pd.DataFrame(rows).sort_values("TransactionDate", ascending=False)
        except Exception as e:
            st.caption(f"FMP fetch failed ({e}) — falling back to mock.")
    # Mock fallback (deterministic per ticker)
    rng = np.random.default_rng(_seed(ticker, "pol"))
    n = int(rng.integers(6, 14))
    for _ in range(n):
        p = MOCK_POLITICIANS[int(rng.integers(0, len(MOCK_POLITICIANS)))]
        bucket = AMOUNT_BUCKETS[int(rng.integers(0, len(AMOUNT_BUCKETS)))]
        is_buy = rng.random() < 0.58
        tx_date = datetime.now() - timedelta(days=int(rng.integers(5, 540)))
        disc_lag = int(rng.integers(7, 75))
        rows.append({
            "Politician": p[0], "Chamber": p[1], "Party": p[2], "State": p[3],
            "Type": "Purchase" if is_buy else "Sale",
            "AmountRange": bucket[0], "AmountMid": bucket[1],
            "TransactionDate": tx_date,
            "DisclosureDate":  tx_date + timedelta(days=disc_lag),
            "Owner": "Self" if rng.random() < 0.6 else "Spouse",
            "Link": "",
        })
    return pd.DataFrame(rows).sort_values("TransactionDate", ascending=False)


def political_signal(trades: pd.DataFrame, *, GREEN: str, RED: str, AMBER: str, MUTED: str) -> dict:
    """Net-flow signal: $ buys minus $ sells over the lookback."""
    if trades.empty:
        return {"net": 0.0, "buys": 0.0, "sells": 0.0, "label": "NO DISCLOSURES", "color": MUTED}
    buys  = trades.loc[trades["Type"].str.contains("Purchase", case=False, na=False), "AmountMid"].sum()
    sells = trades.loc[trades["Type"].str.contains("Sale",     case=False, na=False), "AmountMid"].sum()
    net = buys - sells
    if   net >  100_000: label, color = "BULLISH",     GREEN
    elif net < -100_000: label, color = "BEARISH",     RED
    else:                label, color = "MIXED",       AMBER
    return {"net": net, "buys": buys, "sells": sells, "label": label, "color": color}
