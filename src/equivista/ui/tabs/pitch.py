"""PITCH tab — one-page click-to-report executive summary per ticker."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from equivista.core.formatting import fmt_dollar
from equivista.data.aviation import fetch_flight_history, get_tail_numbers
from equivista.data.peers import build_rv_matrix, discover_peers, style_rv_matrix
from equivista.data.political import fetch_political_trades, political_signal
from equivista.data.tankers import (
    TANKER_REGISTRY, fetch_tanker_voyages, get_tanker_fleet,
)
from equivista.models.forensic_accrual import detect_accrual_anomaly, generate_qoe
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TEXT = theme["TEXT"]; BORDER = theme["BORDER"]
    PURPLE = theme["PURPLE"]
    TICKER_COLORS = theme["TICKER_COLORS"]

    for idx, (tk, d) in enumerate(all_data.items()):
        color = TICKER_COLORS[idx % 5]
        peers = discover_peers(tk)
        rv = build_rv_matrix(tk, peers)
        qoe = generate_qoe(tk)
        breach_years = detect_accrual_anomaly(qoe)
        tails = get_tail_numbers(tk)
        flights = pd.concat(
            [fetch_flight_history(t, n_flights=8) for t in tails], ignore_index=True)
        hub = flights[flights["MergerHub"]]
        fleet = get_tanker_fleet(tk)
        is_energy = tk.upper() in TANKER_REGISTRY
        tanker_voyages = pd.concat(
            [fetch_tanker_voyages(m, n_voyages=8) for _, m, _, _ in fleet],
            ignore_index=True) if is_energy else pd.DataFrame()
        flagged_voyages = (tanker_voyages[tanker_voyages["HighInterest"]]
                           if not tanker_voyages.empty else pd.DataFrame())
        pol_trades = fetch_political_trades(tk)
        pol_sig = political_signal(pol_trades, GREEN=GREEN, RED=RED, AMBER=AMBER, MUTED=MUTED)
        primary_row = rv.loc[tk]

        quality_score = float(np.clip(
            (primary_row["ROIC %"] / 25) * 40
            + (primary_row["Altman Z"] / 5) * 30
            + (1 / max(primary_row["NetDebt/EBITDA"] + 2, 0.5)) * 30,
            0, 100,
        ))
        if quality_score >= 70: q_label, q_color = "STRONG", GREEN
        elif quality_score >= 45: q_label, q_color = "MIXED", AMBER
        else: q_label, q_color = "FRAGILE", RED

        val_pct = rv["EV/EBITDA"].rank(pct=True).loc[tk] * 100
        if val_pct <= 33: v_label, v_color = "DISCOUNT", GREEN
        elif val_pct <= 66: v_label, v_color = "IN-LINE", AMBER
        else: v_label, v_color = "PREMIUM", RED

        ticker_header(tk, f"ONE-PAGE PITCH  ·  PEERS: {' · '.join(peers)}", color)

        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("BUSINESS QUALITY", f"{quality_score:.0f}/100", q_label, q_color, AMBER=AMBER)
        with c2: metric_card("VALUATION VS PEERS",
                             f"{primary_row['EV/EBITDA']:.1f}x EV/EBITDA",
                             f"{v_label}  ·  P{val_pct:.0f}", v_color, AMBER=AMBER)
        with c3:
            f_color = RED if breach_years else GREEN
            f_text = f"{len(breach_years)} ANOMALY YR(S)" if breach_years else "CLEAN"
            metric_card("FORENSIC RISK", f_text, "accrual screen", f_color, AMBER=AMBER)
        with c4:
            a_color = PURPLE if len(hub) >= 2 else MUTED
            metric_card("FLIGHT ANOMALIES", f"{len(hub)} hub trips",
                        "merger-hub clustering", a_color, AMBER=AMBER)

        bullets = [
            f"<b style='color:{color}'>{tk}</b> trades at "
            f"<b>{primary_row['EV/EBITDA']:.1f}x EV/EBITDA</b> "
            f"({val_pct:.0f}th percentile vs {peers}).",
            f"ROIC <b>{primary_row['ROIC %']:.1f}%</b>  ·  "
            f"Altman Z <b>{primary_row['Altman Z']:.2f}</b>  ·  "
            f"NetDebt/EBITDA <b>{primary_row['NetDebt/EBITDA']:.2f}x</b>.",
            (f"<span style='color:{RED}'>⚠ Forensic flag</span>: A/R growth "
             f"outpaced revenue by &gt;15% in {breach_years}.") if breach_years
            else f"<span style='color:{GREEN}'>✓ Quality-of-earnings: clean</span> "
                 "across the lookback window.",
            (f"<span style='color:{PURPLE}'>⚠ Aviation signal</span>: "
             f"{len(hub)} corporate-jet legs to merger-hub airports recently.")
            if len(hub) >= 2 else
            f"<span style='color:{MUTED}'>Aviation: no clustered M&A-hub activity.</span>",
            (f"<span style='color:{PURPLE}'>⚠ Tanker signal</span>: "
             f"{len(flagged_voyages)} voyages touched STS/sanctioned zones across "
             f"{len(fleet)} tracked vessels.")
            if is_energy and len(flagged_voyages) >= 2 else
            (f"<span style='color:{GREEN}'>✓ Tanker fleet: routine deliveries</span> "
             f"across {len(fleet)} vessels — no STS/sanctioned activity.")
            if is_energy else
            f"<span style='color:{MUTED}'>Maritime: not a tracked-fleet issuer.</span>",
            (f"<span style='color:{pol_sig['color']}'>Congressional flow: "
             f"<b>{pol_sig['label']}</b></span>  ·  "
             f"net <b>{fmt_dollar(pol_sig['net'])}</b> across {len(pol_trades)} "
             f"disclosures.") if not pol_trades.empty else
            f"<span style='color:{MUTED}'>Congressional disclosures: none on file.</span>",
        ]
        st.markdown(
            '<div class="card"><div class="card-title">EXECUTIVE SUMMARY</div>'
            + "".join(f'<div style="padding:6px 0;border-bottom:1px solid {BORDER};'
                      f'font-size:12px;color:{TEXT};">▪  {b}</div>' for b in bullets)
            + '</div>',
            unsafe_allow_html=True)

        st.markdown(
            '<div class="card-title" style="margin-top:8px;">PEER SNAPSHOT</div>',
            unsafe_allow_html=True)
        st.dataframe(style_rv_matrix(rv, GREEN=GREEN, RED=RED, AMBER=AMBER, BORDER=BORDER),
                     width='stretch', height=240)
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
