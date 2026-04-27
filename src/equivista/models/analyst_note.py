"""Heuristic AI-style thesis / risk bullet generator."""

from __future__ import annotations

from equivista.config.sectors import SECTOR_BENCH, SECTOR_DEFAULT


def gen_analyst_note(info, metrics):
    roic  = metrics.get("roic"); wacc  = metrics.get("wacc")
    z     = metrics.get("z");    m     = metrics.get("m")
    f     = metrics.get("f");    sloan = metrics.get("sloan")
    roe   = (info.get("returnOnEquity") or 0) * 100
    de    = info.get("debtToEquity") or 0
    if de > 10: de /= 100
    pe    = info.get("trailingPE")
    rev_g = (info.get("revenueGrowth") or 0) * 100
    sec   = info.get("sector") or "default"
    bench = SECTOR_BENCH.get(sec, SECTOR_DEFAULT)
    theses, risks = [], []

    if roic and wacc and roic > wacc:
        theses.append(f"ROIC ({roic:.1f}%) exceeds WACC ({wacc:.1f}%), confirming genuine economic value creation above the cost of capital.")
    if roe > bench.get("roe", 13):
        theses.append(f"ROE of {roe:.1f}% outperforms the {sec} sector benchmark ({bench['roe']:.1f}%), indicating superior capital efficiency.")
    if m is not None and m < -2.22:
        theses.append(f"Beneish M-Score of {m:.2f} indicates high-quality, manipulation-free earnings (below -2.22 threshold).")
    if f is not None and f >= 7:
        theses.append(f"Piotroski F-Score of {f}/9 signals strong fundamental momentum across profitability, leverage, and efficiency.")
    if z is not None and z > 2.99:
        theses.append(f"Altman Z-Score of {z:.2f} places the firm firmly in the Safe Zone with minimal near-term bankruptcy risk.")
    if rev_g > 10:
        theses.append(f"Revenue growth of {rev_g:.1f}% significantly outpaces the market, supporting a premium multiple.")
    if sloan is not None and sloan < -0.05:
        theses.append(f"Sloan Ratio of {sloan:.3f} confirms earnings are backed by strong operating cash flows, not accruals.")
    if de < 0.3:
        theses.append(f"Conservative D/E of {de:.2f}x provides balance sheet resilience and capital allocation optionality.")

    if m is not None and m > -1.78:
        risks.append(f"Beneish M-Score of {m:.2f} exceeds the -1.78 manipulation threshold — forensic earnings review warranted.")
    if z is not None and z < 1.81:
        risks.append(f"Altman Z-Score of {z:.2f} is in the Distress Zone — elevated default probability requires monitoring.")
    elif z is not None and z < 2.99:
        risks.append(f"Altman Z-Score of {z:.2f} sits in the Grey Zone — leverage and liquidity trends need close tracking.")
    if roic and wacc and roic < wacc:
        risks.append(f"ROIC ({roic:.1f}%) trails WACC ({wacc:.1f}%) — capital is deployed below cost, destroying economic value.")
    if f is not None and f < 4:
        risks.append(f"Piotroski F-Score of {f}/9 signals deteriorating fundamentals across multiple financial dimensions.")
    if sloan is not None and sloan > 0.1:
        risks.append(f"High Sloan Ratio of {sloan:.3f} — reported earnings materially exceed cash generation, a quality red flag.")
    if de > 1.5:
        risks.append(f"D/E of {de:.2f}x represents significant leverage risk in a rising rate environment.")
    if pe and bench.get("pe") and pe > bench["pe"]*2:
        risks.append(f"P/E of {pe:.1f}x is 2x+ the sector avg ({bench['pe']:.1f}x) — limited margin of safety at current valuation.")
    if rev_g < -5:
        risks.append(f"Revenue contraction of {rev_g:.1f}% signals structural headwinds or competitive displacement.")

    gt = ["Consistent FCF generation supports durable capital return programs.",
          "Management's capital allocation discipline is a key long-term value driver.",
          "Sector-relative positioning supports a stable competitive moat."]
    gr = ["Rate sensitivity may compress multiples if risk-free rates remain elevated.",
          "Competitive intensity warrants ongoing monitoring of market share trends.",
          "FX and geopolitical exposure may introduce volatility in reported results."]
    while len(theses) < 3: theses.append(gt[len(theses) % len(gt)])
    while len(risks) < 3:  risks.append(gr[len(risks) % len(gr)])
    return theses[:3], risks[:3]
