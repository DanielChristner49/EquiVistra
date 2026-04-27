"""Excel comparison-and-statements workbook builder."""

from __future__ import annotations

import io

import pandas as pd


def build_excel(all_data: dict) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        rows = []
        for tk, d in all_data.items():
            info = d.get("info", {}); m = d.get("metrics", {})
            ev   = m.get("ev_ebitda_data", {})
            rows.append({
                "Ticker": tk, "Company": info.get("longName", tk),
                "Sector": info.get("sector", "N/A"), "Price": info.get("currentPrice"),
                "Market Cap": info.get("marketCap"), "P/E": info.get("trailingPE"),
                "EV/EBITDA": ev.get("ev_ebitda"), "Net Debt/EBITDA": ev.get("nd_ebitda"),
                "ROE %": round((info.get("returnOnEquity") or 0)*100, 2),
                "ROIC %": m.get("roic"), "WACC %": m.get("wacc"),
                "ROIC-WACC": round((m.get("roic") or 0)-(m.get("wacc") or 0), 2),
                "Gross Margin %": round((info.get("grossMargins") or 0)*100, 2),
                "Altman Z": m.get("z"), "Beneish M": m.get("m"),
                "Sloan Ratio": m.get("sloan"), "Piotroski F": m.get("f"),
                "EPV/Share": m.get("epv"), "Implied Growth %": m.get("implied_g"),
            })
        pd.DataFrame(rows).to_excel(writer, sheet_name="Comparison", index=False)
        for tk, d in all_data.items():
            for suf, df in [("Inc", d.get("inc")), ("Bal", d.get("bal")), ("CF", d.get("cf"))]:
                if df is not None and not df.empty:
                    df.to_excel(writer, sheet_name=f"{tk}_{suf}"[:31])
    return buf.getvalue()
