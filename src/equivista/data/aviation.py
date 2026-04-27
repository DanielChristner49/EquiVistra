"""Corporate-jet tail registry + mock OpenSky-shaped flight history + map."""

from __future__ import annotations

from datetime import datetime, timedelta

import folium
import numpy as np
import pandas as pd
import streamlit as st

from equivista.core.seed import _seed

TAIL_REGISTRY = {
    "TSLA": ["N628TS", "N272BG"], "AAPL": ["N2N", "N351A"],
    "MSFT": ["N887WM", "N400BG"], "AMZN": ["N271DV", "N509JB"],
    "META": ["N68MZ", "N28MZ"],   "GOOGL": ["N1SG", "N2SG"],
    "NVDA": ["N526JH", "N727JH"], "JPM":  ["N1JD", "N2JD"],
    "BAC":  ["N1BA", "N2BA"],     "JNJ":  ["N1JJ", "N2JJ"],
}

AIRPORTS = [
    ("KTEB — Teterboro NJ",      40.8501, -74.0606, True),
    ("KJFK — New York JFK",      40.6413, -73.7781, True),
    ("KSFO — San Francisco",     37.6213, -122.3790, True),
    ("KSJC — San Jose",          37.3639, -121.9289, True),
    ("EGGW — London Luton",      51.8747,   -0.3683, True),
    ("EGLF — Farnborough UK",    51.2758,   -0.7763, True),
    ("KIAD — Washington Dulles", 38.9531,  -77.4565, True),
    ("KDAL — Dallas Love",       32.8471,  -96.8518, False),
    ("KAUS — Austin",            30.1945,  -97.6699, False),
    ("KLAS — Las Vegas",         36.0840, -115.1537, False),
    ("KPBI — Palm Beach",        26.6832,  -80.0956, False),
    ("KASE — Aspen",             39.2232, -106.8688, False),
    ("KBED — Bedford MA",        42.4700,  -71.2890, False),
    ("KSNA — Orange County",     33.6757, -117.8682, False),
]


def get_tail_numbers(ticker: str):
    if ticker.upper() in TAIL_REGISTRY:
        return TAIL_REGISTRY[ticker.upper()]
    rng = np.random.default_rng(_seed(ticker, "tail"))
    suffix = ticker.upper()[:2].ljust(2, "X")
    return [f"N{int(rng.integers(100, 999))}{suffix}"]


@st.cache_data(ttl=600, show_spinner=False)
def fetch_flight_history(tail: str, n_flights: int = 8) -> pd.DataFrame:
    """Mock flight history.
    >>> PRODUCTION — OpenSky:
        # import requests, time
        # r = requests.get("https://opensky-network.org/api/flights/aircraft",
        #                  params={"icao24": icao24,
        #                          "begin": int(time.time()) - 7*86400,
        #                          "end":   int(time.time())},
        #                  auth=(USER, PASS), timeout=15)
        # r.raise_for_status(); flights = r.json()
        # Map tail->icao24 via FAA ReleasableAircraft MASTER.txt.
    """
    rng = np.random.default_rng(_seed(tail, "fh"))
    rows, cursor = [], datetime.now() - timedelta(hours=int(rng.integers(2, 18)))
    last_idx = int(rng.integers(0, len(AIRPORTS)))
    for _ in range(n_flights):
        dest_idx = int(rng.integers(0, len(AIRPORTS)))
        if dest_idx == last_idx: dest_idx = (dest_idx + 1) % len(AIRPORTS)
        origin, dest = AIRPORTS[last_idx], AIRPORTS[dest_idx]
        dur = float(rng.uniform(0.7, 6.5))
        depart = cursor - timedelta(hours=dur + float(rng.uniform(8, 36)))
        arrive = depart + timedelta(hours=dur)
        rows.append({
            "DepartUTC": depart, "ArriveUTC": arrive,
            "Origin": origin[0], "OriginLat": origin[1], "OriginLon": origin[2],
            "Destination": dest[0], "DestLat": dest[1], "DestLon": dest[2],
            "DurationHrs": round(dur, 2), "MergerHub": bool(dest[3]), "Tail": tail,
        })
        cursor, last_idx = depart, dest_idx
    return pd.DataFrame(rows).sort_values("DepartUTC", ascending=False).reset_index(drop=True)


def render_flight_map(flights, *, AMBER: str, PURPLE: str, GREEN: str):
    if flights.empty:
        return folium.Map(location=[39.5, -98.35], zoom_start=4, tiles="CartoDB positron")
    cy = flights[["OriginLat", "DestLat"]].values.mean()
    cx = flights[["OriginLon", "DestLon"]].values.mean()
    m = folium.Map(location=[cy, cx], zoom_start=3, tiles="CartoDB positron")
    for i, row in flights.iloc[::-1].reset_index().iterrows():
        is_recent = (i + 1) == len(flights)
        color = AMBER if is_recent else (PURPLE if row["MergerHub"] else "#5a5a8a")
        weight = 4 if is_recent else 2
        folium.PolyLine(
            [(row["OriginLat"], row["OriginLon"]), (row["DestLat"], row["DestLon"])],
            color=color, weight=weight, opacity=0.85,
            tooltip=f"{row['Origin']} → {row['Destination']}  ({row['DurationHrs']}h)",
        ).add_to(m)
        folium.CircleMarker((row["OriginLat"], row["OriginLon"]),
                            radius=3, color="#888", fill=True, fill_opacity=0.8).add_to(m)
        folium.CircleMarker((row["DestLat"], row["DestLon"]), radius=5,
                            color=PURPLE if row["MergerHub"] else GREEN,
                            fill=True, fill_opacity=0.9,
                            tooltip=row["Destination"] +
                            (" — MERGER HUB" if row["MergerHub"] else "")).add_to(m)
    return m
