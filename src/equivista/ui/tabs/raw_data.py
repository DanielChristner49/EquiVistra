"""RAW DATA tab — collapsible income / balance / cashflow statements."""

from __future__ import annotations

import numpy as np
import streamlit as st

from equivista.ui.components import ticker_header


def render(all_data: dict, theme: dict) -> None:
    TICKER_COLORS = theme["TICKER_COLORS"]

    def fmt_cell(x):
        if isinstance(x, (int, float)) and not (isinstance(x, float) and np.isnan(x)):
            return f"${x/1e9:.3f}B"
        return x

    for idx, (tk, d) in enumerate(all_data.items()):
        color = TICKER_COLORS[idx % 5]
        ticker_header(tk, "RAW FINANCIAL STATEMENTS", color)
        with st.expander(f"{tk}  —  Income Statement"):
            if d["inc"] is not None and not d["inc"].empty:
                st.dataframe(d["inc"].apply(lambda col: col.map(fmt_cell)), width='stretch')
            else: st.caption("No data.")
        with st.expander(f"{tk}  —  Balance Sheet"):
            if d["bal"] is not None and not d["bal"].empty:
                st.dataframe(d["bal"].apply(lambda col: col.map(fmt_cell)), width='stretch')
            else: st.caption("No data.")
        with st.expander(f"{tk}  —  Cash Flow Statement"):
            if d["cf"] is not None and not d["cf"].empty:
                st.dataframe(d["cf"].apply(lambda col: col.map(fmt_cell)), width='stretch')
            else: st.caption("No data.")
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
