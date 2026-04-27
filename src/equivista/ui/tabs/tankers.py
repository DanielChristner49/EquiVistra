"""TANKERS tab — oil-tanker voyage history + map + roster."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from equivista.data.tankers import (
    fetch_tanker_voyages, get_tanker_fleet, render_tanker_map,
)
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]
    MUTED = theme["MUTED"]
    PURPLE = theme["PURPLE"]; BLUE = theme["BLUE"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    n_voy = st.slider("VOYAGE HISTORY (LEGS)", 4, 14, 8, key="n_voyages")
    for idx, (tk, d) in enumerate(all_data.items()):
        color = TICKER_COLORS[idx % 5]
        fleet = get_tanker_fleet(tk)
        fleet_str = ' · '.join(f"{n} (MMSI {m})" for n, m, _, _ in fleet)
        ticker_header(tk, f"OIL TANKER FLEET  ·  {fleet_str}", color)

        voyages = pd.concat(
            [fetch_tanker_voyages(m, n_voyages=n_voy) for _, m, _, _ in fleet],
            ignore_index=True,
        ).sort_values("DepartUTC", ascending=False).reset_index(drop=True)
        flagged = voyages[voyages["HighInterest"]]
        total_cargo = voyages["CargoMMbbl"].sum() if not voyages.empty else 0

        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("FLEET SIZE", str(len(fleet)),
                             f"{sum(dwt for _,_,_,dwt in fleet)} kt DWT", color, AMBER=AMBER)
        with c2: metric_card("TOTAL VOYAGES", str(len(voyages)),
                             "tracked window", AMBER, AMBER=AMBER)
        with c3: metric_card("HIGH-INTEREST CALLS", str(len(flagged)),
                             "STS / sanctioned zones",
                             PURPLE if len(flagged) >= 2 else MUTED, AMBER=AMBER)
        with c4: metric_card("CARGO MOVED", f"{total_cargo:.1f} MMbbl",
                             "across all voyages", BLUE, AMBER=AMBER)

        if len(flagged) >= 2:
            st.markdown(
                f'<div class="card" style="border-color:{PURPLE};">'
                f'<span style="color:{PURPLE};font-size:11px;letter-spacing:2px;">'
                f'⚑ DARK-FLEET ALERT  ·  {len(flagged)} VOYAGES TOUCHED STS / '
                f'SANCTIONED ZONES  ·  POSSIBLE COMPLIANCE EXPOSURE</span></div>',
                unsafe_allow_html=True)

        roster = pd.DataFrame(fleet, columns=["Vessel", "MMSI", "IMO", "DWT (kt)"])
        st.markdown('<div class="card-title">FLEET ROSTER</div>', unsafe_allow_html=True)
        st.dataframe(roster, width='stretch', hide_index=True, height=140)

        map_col, table_col = st.columns([1.4, 1])
        with map_col:
            st.markdown(
                '<div class="card-title">VOYAGE PATHS  ·  AMBER = MOST RECENT  ·  '
                'PURPLE = HIGH INTEREST</div>', unsafe_allow_html=True)
            st_folium(render_tanker_map(voyages, AMBER=AMBER, PURPLE=PURPLE, BLUE=BLUE, GREEN=GREEN),
                      height=460, width='stretch', returned_objects=[],
                      key=f"tankermap_{tk}")
        with table_col:
            st.markdown('<div class="card-title">RECENT VOYAGES</div>', unsafe_allow_html=True)
            view = voyages.assign(
                DepartUTC=lambda x: x["DepartUTC"].dt.strftime("%Y-%m-%d"),
                Flag=lambda x: x["HighInterest"].map(lambda b: "⚑ HIGH" if b else "·"),
            )[["DepartUTC", "MMSI", "Origin", "Destination",
               "DurationDays", "CargoMMbbl", "Flag"]]

            def _hl_voy(row):
                if "HIGH" in row["Flag"]:
                    return [f"background-color: rgba(124,58,237,0.10); color: {PURPLE};"] * len(row)
                return [""] * len(row)

            st.dataframe(view.style.apply(_hl_voy, axis=1),
                         width='stretch', hide_index=True, height=460)
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
