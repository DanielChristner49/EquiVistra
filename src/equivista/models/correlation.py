"""Cross-stream signal correlation engine (politicians + jets + tankers)."""

from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd

from equivista.core.formatting import fmt_dollar

# Map a destination airport name to a ticker domicile city for proximity matching
CITY_HUBS = {
    "TULSA":   ["OKE", "WMB", "DVN"],
    "HOUSTON": ["XOM", "COP", "MRO", "PXD", "SLB", "BKR", "HAL"],
    "DALLAS":  ["XOM", "OXY", "EOG"],
    "NEW YORK": ["JPM", "BAC", "GS", "MS", "C", "BLK", "AXP"],
    "SAN FRANCISCO": ["AAPL", "GOOGL", "META", "CRM", "ORCL", "NVDA"],
    "AUSTIN":  ["TSLA", "ORCL"],
    "PALO ALTO": ["TSLA", "META", "GOOGL"],
    "BENTONVILLE": ["WMT"],
}


def _build_correlations(primary: str, trades, flights, voyages,
                         win_days: int, min_size: float,
                         *, RED: str, AMBER: str, BLUE: str, MUTED: str) -> pd.DataFrame:
    """Return a DataFrame of correlated events ranked by signal strength."""
    records = []
    if trades is None or trades.empty:
        return pd.DataFrame(records)

    big_trades = trades[trades["AmountMid"] >= min_size * 1000].copy()
    if big_trades.empty:
        return pd.DataFrame(records)

    # Pre-tag flights with possible related ticker via origin/dest city
    flights = flights.copy() if flights is not None else pd.DataFrame()
    if not flights.empty:
        def _tag(row):
            hits = set()
            for city, tkrs in CITY_HUBS.items():
                if city in row["Destination"].upper() or city in row["Origin"].upper():
                    hits |= set(tkrs)
            return list(hits)
        flights["RelatedTickers"] = flights.apply(_tag, axis=1)

    for _, tr in big_trades.iterrows():
        tx = tr["TransactionDate"]
        if pd.isna(tx): continue
        score = 0
        evidence = []
        sources = ["POL"]

        base = min(40, np.log10(max(tr["AmountMid"], 1)) * 8)
        score += float(base)
        committee_kw = ""
        tname = tr["Politician"].upper()
        if any(k in tname for k in ("TUBERVILLE", "WHITEHOUSE", "WYDEN",
                                    "MULLIN", "CAPITO")):
            committee_kw = "  ⚑ ENERGY/FINANCE COMMITTEE"
            score += 10
        evidence.append(
            f"{tx.strftime('%Y-%m-%d')}  ·  <b>{tr['Politician']}</b>"
            f" ({tr['Chamber']}-{tr['Party']}) {tr['Type']} "
            f"<b>{fmt_dollar(tr['AmountMid'])}</b>{committee_kw}")

        jet_window_end = tx + timedelta(days=win_days)
        if not flights.empty:
            jet_hits = flights[
                (flights["DepartUTC"] >= tx) &
                (flights["DepartUTC"] <= jet_window_end)
            ]
            for _, f in jet_hits.iterrows():
                related = f.get("RelatedTickers", [])
                is_related = primary in related
                is_hub = bool(f["MergerHub"])
                if not (is_related or is_hub): continue
                delta = (f["DepartUTC"] - tx).days
                score += 25 if is_related else 12
                sources.append("JET")
                tag = " ⚑ ACQUIRER PROXY" if is_related else " ⚑ MERGER HUB"
                evidence.append(
                    f"+{delta}d  ·  Jet leg <b>{f['Origin']} → "
                    f"{f['Destination']}</b>{tag}")

        if voyages is not None and not voyages.empty:
            voy_hits = voyages[
                (voyages["DepartUTC"] >= tx) &
                (voyages["DepartUTC"] <= tx + timedelta(days=win_days * 2))
                & voyages["HighInterest"]
            ]
            for _, v in voy_hits.iterrows():
                delta = (v["DepartUTC"] - tx).days
                score += 18
                sources.append("TNK")
                evidence.append(
                    f"+{delta}d  ·  Tanker <b>{v['Origin']} → "
                    f"{v['Destination']}</b>  ·  {v['CargoMMbbl']} MMbbl  "
                    "⚑ HIGH-INTEREST ZONE")

        score = float(np.clip(score, 0, 100))
        if score >= 70: tier, color = "SMOKING GUN", RED
        elif score >= 45: tier, color = "STRONG SIGNAL", AMBER
        elif score >= 25: tier, color = "WORTH WATCHING", BLUE
        else: tier, color = "LOW SIGNAL", MUTED

        records.append({
            "Anchor": tx, "Politician": tr["Politician"],
            "Trade": f"{tr['Type']} {fmt_dollar(tr['AmountMid'])}",
            "Score": score, "Tier": tier, "Color": color,
            "Sources": " · ".join(dict.fromkeys(sources)),
            "Evidence": evidence,
        })

    if not records: return pd.DataFrame(records)
    return pd.DataFrame(records).sort_values("Score", ascending=False).reset_index(drop=True)
