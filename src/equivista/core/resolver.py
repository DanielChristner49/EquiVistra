"""Free-text → ticker resolver (uses :data:`NAME_MAP`)."""

from __future__ import annotations

import difflib
from typing import Tuple

from equivista.core.name_map import NAME_MAP


def resolve(q: str) -> Tuple[str, str]:
    q = q.strip()
    qu = q.upper()
    ql = q.lower().replace("&", "").replace(",", "").replace(".", "").replace("-", "").strip()
    # Check name-map FIRST so "google", "apple", "tesla" etc. don't fall through
    # to the short-token branch and get sent to Yahoo as a literal symbol.
    if ql in NAME_MAP and NAME_MAP[ql]:
        return NAME_MAP[ql], f"{q.title()} → {NAME_MAP[ql]}"
    if len(q) <= 5 and q.replace("-", "").replace(".", "").isalnum():
        return qu, f"Ticker: {qu}"
    close = difflib.get_close_matches(ql, list(NAME_MAP.keys()), n=1, cutoff=0.55)
    if close and NAME_MAP.get(close[0]):
        return NAME_MAP[close[0]], f"~{close[0].title()} → {NAME_MAP[close[0]]}"
    return qu, f"Raw: {qu}"
