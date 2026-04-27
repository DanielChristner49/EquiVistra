"""Macro stress test — shocks revenue & costs and recomputes Z, coverage, etc."""

from __future__ import annotations

from equivista.core.series import _row, _v


def run_stress_test(info, inc, bal, cf, rev_shock, cost_shock):
    try:
        rev   = _v(_row(inc, ["Total Revenue"]))
        cogs  = _v(_row(inc, ["Cost Of Revenue"])) or 0
        sga   = _v(_row(inc, ["Selling General And Administration", "Selling General Administrative"])) or 0
        ebit  = _v(_row(inc, ["EBIT", "Operating Income"]))
        ni    = _v(_row(inc, ["Net Income"]))
        ta    = _v(_row(bal, ["Total Assets"]))
        tl    = _v(_row(bal, ["Total Liabilities Net Minority Interest", "Total Liabilities"]))
        ca    = _v(_row(bal, ["Current Assets", "Total Current Assets"]))
        cl    = _v(_row(bal, ["Current Liabilities", "Total Current Liabilities"]))
        re    = _v(_row(bal, ["Retained Earnings"]))
        ie    = abs(_v(_row(inc, ["Interest Expense"])) or 0)
        mc    = info.get("marketCap") or 0
        tx    = info.get("effectiveTaxRate") or 0.21
        if tx > 1: tx /= 100
        if None in (rev, ebit, ta, tl, ca, cl) or ta == 0: return None

        s_rev   = rev * (1 + rev_shock)
        s_cogs  = cogs * (1 + cost_shock)
        s_gross = s_rev - s_cogs
        s_ebit  = s_gross - sga
        s_ni    = s_ebit * (1 - tx)

        wc = ca - cl
        x1 = wc / ta
        x2 = (re or 0) / ta
        x3 = s_ebit / ta
        x4 = mc / max(tl, 1)
        x5 = s_rev / ta
        s_z = round(1.2*x1 + 1.4*x2 + 3.3*x3 + 0.6*x4 + 1.0*x5, 2)

        orig_gm = (rev - cogs) / rev * 100 if rev > 0 else 0
        s_gm    = s_gross / s_rev * 100 if s_rev > 0 else 0
        orig_cov = ebit / ie if ie > 0 else None
        s_cov    = s_ebit / ie if ie > 0 else None

        return {
            "orig_rev": rev,    "s_rev": s_rev,
            "orig_gm":  orig_gm,"s_gm": s_gm,
            "orig_ebit": ebit,  "s_ebit": s_ebit,
            "orig_ni": ni,      "s_ni": s_ni,
            "orig_z": None,     "s_z": s_z,
            "orig_cov": orig_cov,"s_cov": s_cov,
        }
    except Exception:
        return None
