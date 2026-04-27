"""Sidebar widgets — currently the dark-mode toggle."""

from __future__ import annotations

import streamlit as st


def render_dark_toggle() -> bool:
    with st.sidebar:
        st.markdown(
            "<div style='font-family:Inter,sans-serif;font-size:11px;letter-spacing:0.18em;"
            "color:#718096;font-weight:600;margin-bottom:6px;'>APPEARANCE</div>",
            unsafe_allow_html=True)
        return st.toggle("🌙  Dark mode", value=False, key="dark_mode",
                         help="Switch between Arctic Institutional (light) "
                              "and Midnight Institutional (dark).")
