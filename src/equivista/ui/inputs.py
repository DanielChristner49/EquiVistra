"""Top-of-page ticker input row."""

from __future__ import annotations

from typing import List, Tuple

import streamlit as st

from equivista.core.resolver import resolve


def render(*, MUTED: str) -> Tuple[List[Tuple[str, str]], bool]:
    """Render five ticker text-inputs + RUN button.

    Returns ``(resolved, run_clicked)``.  ``resolved`` is a list of
    ``(ticker, message)`` tuples for non-empty entries.
    """
    in_cols = st.columns([1, 1, 1, 1, 1, 0.7])
    raw_inputs: list[str] = []
    for i in range(5):
        with in_cols[i]:
            v = st.text_input(f"TICKER {i+1}", placeholder="AAPL or Apple", key=f"inp_{i}")
            raw_inputs.append(v.strip())
    with in_cols[5]:
        st.markdown('<div style="height:28px"></div>', unsafe_allow_html=True)
        run_btn = st.button("▶  RUN", width='stretch')

    resolved = [resolve(r) for r in raw_inputs if r]
    if resolved:
        st.markdown("  ◦  ".join(
            f'<span style="color:{MUTED};font-size:11px">{msg}</span>'
            for _, msg in resolved), unsafe_allow_html=True)
    return resolved, run_btn
