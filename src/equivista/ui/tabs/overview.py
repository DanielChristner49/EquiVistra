"""OVERVIEW tab — KPI cards + analyst thesis/risk bullets per ticker."""

from __future__ import annotations

import streamlit as st

from equivista.core.formatting import fmt_dollar, fmt_pct, fmt_x
from equivista.models.analyst_note import gen_analyst_note
from equivista.ui.components import metric_card, ticker_header


def render(all_data: dict, theme: dict) -> None:
    AMBER = theme["AMBER"]; GREEN = theme["GREEN"]; RED = theme["RED"]
    MUTED = theme["MUTED"]; TICKER_COLORS = theme["TICKER_COLORS"]

    for idx, (tk, d) in enumerate(all_data.items()):
        info = d["info"]; m = d["metrics"]
        color = TICKER_COLORS[idx % 5]
        ev = m.get("ev_ebitda_data", {})
        theses, risks = gen_analyst_note(info, m)
        ticker_header(tk, info.get("longName", tk), color)

        price = info.get("currentPrice") or info.get("regularMarketPrice")
        roe = (info.get("returnOnEquity") or 0)*100  # noqa: F841
        pe = info.get("trailingPE")
        roic = m.get("roic"); wacc = m.get("wacc"); f_sc = m.get("f")

        c1, c2, c3, c4, c5, c6 = st.columns(6)
        with c1: st.markdown(metric_card("PRICE", f"${price:.2f}" if price else "N/A", info.get("exchange",""), color, AMBER=AMBER), unsafe_allow_html=True)
        with c2: st.markdown(metric_card("MARKET CAP", fmt_dollar(info.get("marketCap")), info.get("sector",""), color, AMBER=AMBER), unsafe_allow_html=True)
        with c3: st.markdown(metric_card("P/E  |  EV/EBITDA", f"{fmt_x(pe)}  |  {fmt_x(ev.get('ev_ebitda'))}", "Valuation Multiples", color, AMBER=AMBER), unsafe_allow_html=True)
        with c4:
            nd = ev.get("nd_ebitda")
            nd_c = GREEN if nd and nd < 2 else RED if nd and nd > 4 else AMBER
            st.markdown(metric_card("NET DEBT / EBITDA", fmt_x(nd), "Leverage (Energy/Util.)", nd_c, AMBER=AMBER), unsafe_allow_html=True)
        with c5:
            sp_c = GREEN if (roic and wacc and roic > wacc) else RED
            st.markdown(metric_card("ROIC / WACC", f"{fmt_pct(roic)} / {fmt_pct(wacc)}", "Value Creation Spread", sp_c, AMBER=AMBER), unsafe_allow_html=True)
        with c6:
            f_c = GREEN if f_sc and f_sc >= 7 else RED if f_sc is not None and f_sc < 4 else AMBER
            st.markdown(metric_card("PIOTROSKI F", f"{f_sc}/9" if f_sc is not None else "N/A", "Fundamental Score", f_c, AMBER=AMBER), unsafe_allow_html=True)

        an1, an2 = st.columns(2)
        with an1:
            b = "".join(f'<div style="color:{GREEN};font-size:12px;margin:8px 0;padding:6px 8px;border-left:2px solid {GREEN}">✦ {t}</div>' for t in theses)
            st.markdown(f'<div class="card"><div class="card-title">▲ INVESTMENT THESIS</div>{b}</div>', unsafe_allow_html=True)
        with an2:
            b = "".join(f'<div style="color:{RED};font-size:12px;margin:8px 0;padding:6px 8px;border-left:2px solid {RED}">✦ {r}</div>' for r in risks)
            st.markdown(f'<div class="card"><div class="card-title">▼ CRITICAL RISKS</div>{b}</div>', unsafe_allow_html=True)

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
