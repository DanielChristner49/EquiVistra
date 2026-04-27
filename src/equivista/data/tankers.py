"""Oil-tanker fleet registry + mock voyage history (AISStream proxy)."""

from __future__ import annotations

from datetime import datetime, timedelta

import folium
import numpy as np
import pandas as pd
import streamlit as st

from equivista.core.seed import _seed

TANKER_REGISTRY = {
    "XOM":  [("EXXON VALDEZ II", "367123450", "9876541", 320),
             ("BAYTOWN VOYAGER", "367123451", "9876542", 158)],
    "CVX":  [("CHEVRON PACIFIC", "367223450", "9786541", 305),
             ("TEXACO STAR",     "367223451", "9786542", 115)],
    "COP":  [("CONOCO TRADER",   "367323450", "9686541", 210)],
    "SHEL": [("SHELL ANTARES",   "235123450", "9586541", 312),
             ("SHELL ARCTURUS",  "235123451", "9586542", 295)],
    "BP":   [("BRITISH RANGER",  "232123450", "9486541", 308),
             ("BRITISH MARINER", "232123451", "9486542", 158)],
    "MPC":  [("GARYVILLE",       "367423450", "9386541", 105)],
    "VLO":  [("VALERO TEXAS",    "367523450", "9286541", 115)],
    "EQNR": [("EQUINOR ARCTIC",  "257123450", "9186541", 285)],
    "TTE":  [("TOTAL ATLANTIC",  "227123450", "9086541", 318)],
    "PSX":  [("FREEPORT SPIRIT", "367623450", "8986541", 158)],
}

OIL_PORTS = [
    ("Houston Ship Channel TX",   29.7300,  -95.0100, False),
    ("Corpus Christi TX",         27.8120,  -97.3960, False),
    ("LOOP — Louisiana Offshore", 28.8850,  -90.0250, False),
    ("Rotterdam EUROPOORT NL",    51.9530,    4.0270, False),
    ("Singapore — Jurong",         1.2900,  103.7000, False),
    ("Fujairah AE — bunker hub",  25.1130,   56.3470, False),
    ("Ras Tanura SA",             26.6450,   50.1700, False),
    ("Yeosu KR",                  34.7600,  127.7500, False),
    ("Ningbo-Zhoushan CN",        29.8740,  121.5500, False),
    ("Sikka IN — Reliance",       22.4700,   69.8200, True),
    ("Lome TG — STS anchorage",    6.1170,    1.2900, True),
    ("Kalamata GR — STS",         36.9700,   22.1100, True),
    ("Karachi PK — STS",          24.8200,   66.9500, True),
    ("Kozmino RU — Pacific",      42.7900,  133.0900, True),
    ("Vostochny RU",              42.7400,  133.0700, True),
    ("Kharg Island IR",           29.2500,   50.3300, True),
    ("Novorossiysk RU",           44.7200,   37.7800, True),
    ("Primorsk RU — Baltic",      60.3640,   28.6140, True),
]


@st.cache_data(ttl=600, show_spinner=False)
def fetch_tanker_voyages(mmsi: str, n_voyages: int = 8) -> pd.DataFrame:
    """Mock voyage history per-vessel.

    >>> PRODUCTION — AISStream.io WebSocket feed: see source for full snippet.
    """
    rng = np.random.default_rng(_seed(mmsi, "voy"))
    rows, cursor = [], datetime.now() - timedelta(hours=int(rng.integers(4, 72)))
    last_idx = int(rng.integers(0, len(OIL_PORTS)))
    for _ in range(n_voyages):
        dest_idx = int(rng.integers(0, len(OIL_PORTS)))
        if dest_idx == last_idx: dest_idx = (dest_idx + 1) % len(OIL_PORTS)
        origin, dest = OIL_PORTS[last_idx], OIL_PORTS[dest_idx]
        days = float(rng.uniform(5, 25))
        depart = cursor - timedelta(days=days + float(rng.uniform(1, 4)))
        arrive = depart + timedelta(days=days)
        cargo = float(np.clip(rng.normal(1.8, 0.6), 0.4, 3.2))
        rows.append({
            "DepartUTC": depart, "ArriveUTC": arrive,
            "Origin": origin[0], "OriginLat": origin[1], "OriginLon": origin[2],
            "Destination": dest[0], "DestLat": dest[1], "DestLon": dest[2],
            "DurationDays": round(days, 1),
            "CargoMMbbl":   round(cargo, 2),
            "HighInterest": bool(dest[3] or origin[3]),
            "MMSI": mmsi,
        })
        cursor, last_idx = depart, dest_idx
    return pd.DataFrame(rows).sort_values("DepartUTC", ascending=False).reset_index(drop=True)


def get_tanker_fleet(ticker: str):
    """Return list of (name, mmsi, imo, dwt) tuples for an issuer."""
    if ticker.upper() in TANKER_REGISTRY:
        return TANKER_REGISTRY[ticker.upper()]
    rng = np.random.default_rng(_seed(ticker, "tanker"))
    return [(f"{ticker.upper()} VOYAGER",
             str(int(rng.integers(200000000, 700000000))),
             str(int(rng.integers(8000000, 9999999))),
             int(rng.integers(80, 320)))]


def render_tanker_map(voyages, *, AMBER: str, PURPLE: str, BLUE: str, GREEN: str):
    if voyages.empty:
        return folium.Map(location=[20, 0], zoom_start=2, tiles="CartoDB positron")
    cy = voyages[["OriginLat", "DestLat"]].values.mean()
    cx = voyages[["OriginLon", "DestLon"]].values.mean()
    m = folium.Map(location=[cy, cx], zoom_start=2, tiles="CartoDB positron")
    for i, row in voyages.iloc[::-1].reset_index().iterrows():
        is_recent = (i + 1) == len(voyages)
        color = AMBER if is_recent else (PURPLE if row["HighInterest"] else BLUE)
        folium.PolyLine(
            [(row["OriginLat"], row["OriginLon"]), (row["DestLat"], row["DestLon"])],
            color=color, weight=4 if is_recent else 2, opacity=0.85,
            tooltip=(f"{row['Origin']} → {row['Destination']}  ·  "
                     f"{row['DurationDays']}d  ·  {row['CargoMMbbl']} MMbbl"),
        ).add_to(m)
        folium.CircleMarker((row["OriginLat"], row["OriginLon"]),
                            radius=3, color="#888", fill=True, fill_opacity=0.8).add_to(m)
        folium.CircleMarker((row["DestLat"], row["DestLon"]), radius=6,
                            color=PURPLE if row["HighInterest"] else GREEN,
                            fill=True, fill_opacity=0.9,
                            tooltip=row["Destination"] +
                            (" — HIGH INTEREST ZONE" if row["HighInterest"] else "")).add_to(m)
    return m
