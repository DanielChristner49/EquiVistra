"""AVIATION tab — corporate-jet flight history + map + table."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from equivista.data.aviation import (
    fetch_flight_history, get_tail_numbers, render_flight_map,
)
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]
    MUTED = theme["MUTED"]
    PURPLE = theme["PURPLE"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    n_flights = st.slider("FLIGHT HISTORY (LEGS)", 4, 14, 8, key="n_flights")
    for idx, (tk, d) in enumerate(all_data.items()):
        color = TICKER_COLORS[idx % 5]
        tails = get_tail_numbers(tk)
        ticker_header(tk, f"CORPORATE AVIATION  ·  TAILS: {' · '.join(tails)}", color)

        flights = pd.concat(
            [fetch_flight_history(t, n_flights=n_flights) for t in tails],
            ignore_index=True,
        ).sort_values("DepartUTC", ascending=False).reset_index(drop=True)
        hub = flights[flights["MergerHub"]]

        c1, c2, c3 = st.columns(3)
        with c1: metric_card("TOTAL LEGS", str(len(flights)), "tracked window", color, AMBER=AMBER)
        with c2: metric_card("MERGER HUBS", str(len(hub)),
                             "NYC · SF · LON · DC", PURPLE if len(hub) >= 2 else MUTED, AMBER=AMBER)
        with c3:
            avg_dur = flights["DurationHrs"].mean() if not flights.empty else 0
            metric_card("AVG DURATION", f"{avg_dur:.1f}h", "per leg", AMBER, AMBER=AMBER)

        if len(hub) >= 2:
            st.markdown(
                f'<div class="card" style="border-color:{PURPLE};">'
                f'<span style="color:{PURPLE};font-size:11px;letter-spacing:2px;">'
                f'⚑ HIGH-INTEREST ALERT  ·  {len(hub)} LEGS TO MERGER HUBS  ·  '
                f'POSSIBLE DEAL-FLOW SIGNAL</span></div>',
                unsafe_allow_html=True)

        map_col, table_col = st.columns([1.4, 1])
        with map_col:
            st.markdown(
                '<div class="card-title">FLIGHT PATH  ·  AMBER = MOST RECENT  ·  '
                'PURPLE = MERGER HUB</div>', unsafe_allow_html=True)
            st_folium(render_flight_map(flights, AMBER=AMBER, PURPLE=PURPLE, GREEN=GREEN),
                      height=420, width='stretch', returned_objects=[],
                      key=f"map_{tk}")
        with table_col:
            st.markdown('<div class="card-title">RECENT DESTINATIONS</div>', unsafe_allow_html=True)
            view = flights.assign(
                DepartUTC=lambda x: x["DepartUTC"].dt.strftime("%Y-%m-%d %H:%M"),
                Hub=lambda x: x["MergerHub"].map(lambda b: "⚑ HUB" if b else "·"),
            )[["DepartUTC", "Tail", "Origin", "Destination", "DurationHrs", "Hub"]]

            def _hl(row):
                if "HUB" in row["Hub"]:
                    return [f"background-color: rgba(124,58,237,0.10); color: {PURPLE};"] * len(row)
                return [""] * len(row)

            st.dataframe(view.style.apply(_hl, axis=1),
                         width='stretch', hide_index=True, height=420)
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
