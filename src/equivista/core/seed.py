"""Deterministic per-ticker seed generator (md5-based)."""

import hashlib


def _seed(ticker: str, salt: str = "") -> int:
    return int(hashlib.md5(f"{ticker.upper()}::{salt}".encode()).hexdigest()[:8], 16)
