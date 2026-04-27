"""Tiny helpers for safely pulling rows/values from yfinance DataFrames."""

from __future__ import annotations

from typing import Iterable, Optional

import numpy as np
import pandas as pd


def _row(df: Optional[pd.DataFrame], keys: Iterable[str]):
    if df is None or df.empty:
        return None
    for k in keys:
        if k in df.index:
            r = df.loc[k].dropna()
            if len(r) > 0:
                return r
    return None


def _v(s, pos: int = 0) -> Optional[float]:
    if s is None or len(s) == 0:
        return None
    try:
        v = float(s.iloc[pos])
        return None if (np.isnan(v) or np.isinf(v)) else v
    except Exception:
        return None


def _avg(s, n: int = 3) -> Optional[float]:
    if s is None or len(s) == 0:
        return None
    vals = [_v(s, i) for i in range(min(n, len(s)))]
    vals = [v for v in vals if v is not None]
    return float(np.mean(vals)) if vals else None
