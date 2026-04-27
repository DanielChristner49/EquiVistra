"""Valuation models: ROIC, WACC, EPV, reverse DCF, sensitivity, EV/EBITDA."""

from __future__ import annotations

from equivista.core.series import _avg, _row, _v


def calc_roic(info, inc, bal):
    try:
        op   = _v(_row(inc, ["EBIT", "Operating Income"]))
        tx   = info.get("effectiveTaxRate") or 0.21
        if tx > 1: tx /= 100
        eq   = _v(_row(bal, ["Stockholders Equity", "Total Equity Gross Minority Interest"]))
        ltd  = _v(_row(bal, ["Long Term Debt"]))
        cash = _v(_row(bal, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"]))
        ic   = (eq or 0) + (ltd or 0) - (cash or 0)
        return round((op or 0)*(1-tx)/ic*100, 2) if ic and ic != 0 else None
    except Exception:
        return None


def calc_wacc(info, inc, bal):
    try:
        beta  = info.get("beta") or 1.0
        ke    = 0.045 + beta * 0.055
        mc    = info.get("marketCap") or 0
        ltd   = _v(_row(bal, ["Long Term Debt"])) or 0
        std   = _v(_row(bal, ["Current Debt", "Short Term Debt"])) or 0
        td    = ltd + std
        ie    = abs(_v(_row(inc, ["Interest Expense"])) or 0)
        kd    = ie / td if td > 0 else 0.05
        tx    = info.get("effectiveTaxRate") or 0.21
        if tx > 1: tx /= 100
        tc    = mc + td
        if tc == 0: return None, None, None
        wacc  = (mc/tc)*ke + (td/tc)*kd*(1-tx)
        return round(wacc*100, 2), round(ke*100, 2), round(kd*(1-tx)*100, 2)
    except Exception:
        return None, None, None


def calc_epv(info, inc, bal):
    try:
        ebit_s = _row(inc, ["EBIT", "Operating Income"])
        if ebit_s is None: return None
        avg_e = _avg(ebit_s, 3)
        if avg_e is None: return None
        tx = info.get("effectiveTaxRate") or 0.21
        if tx > 1: tx /= 100
        wacc, _, _ = calc_wacc(info, inc, bal)
        if not wacc or wacc <= 0: return None
        cash = _v(_row(bal, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"])) or 0
        ltd  = _v(_row(bal, ["Long Term Debt"])) or 0
        shares = info.get("sharesOutstanding") or 1
        epv_eq = avg_e*(1-tx)/(wacc/100) + cash - ltd
        return round(epv_eq/shares, 2)
    except Exception:
        return None


def calc_reverse_dcf(info, inc, bal, cf):
    try:
        price  = info.get("currentPrice") or info.get("regularMarketPrice")
        shares = info.get("sharesOutstanding")
        fcf_s  = _row(cf, ["Free Cash Flow"])
        if fcf_s is not None:
            fcf_val = _v(fcf_s)
        else:
            cfo = _v(_row(cf, ["Operating Cash Flow", "Cash Flow From Operations"]))
            cap = _v(_row(cf, ["Capital Expenditure"]))
            fcf_val = (cfo or 0) + (cap or 0)
        if None in (price, shares, fcf_val) or fcf_val <= 0 or shares == 0: return None
        mc = price * shares
        wacc, _, _ = calc_wacc(info, inc, bal)
        if not wacc or wacc <= 0: return None
        w = wacc/100; tg = 0.025
        lo, hi = -0.5, 1.5
        for _ in range(60):
            g = (lo+hi)/2
            if w <= tg: return None
            npv = sum(fcf_val*(1+g)**t/(1+w)**t for t in range(1, 11))
            tv  = fcf_val*(1+g)**10*(1+tg)/(w-tg)/(1+w)**10
            if npv+tv > mc: hi = g
            else: lo = g
        return round((lo+hi)/2*100, 2)
    except Exception:
        return None


def calc_sensitivity(info, inc, bal, cf):
    try:
        fcf_s = _row(cf, ["Free Cash Flow"])
        if fcf_s is not None:
            fcf_val = _v(fcf_s)
        else:
            cfo = _v(_row(cf, ["Operating Cash Flow", "Cash Flow From Operations"]))
            cap = _v(_row(cf, ["Capital Expenditure"]))
            fcf_val = (cfo or 0) + (cap or 0)
        shares = info.get("sharesOutstanding") or 1
        wacc, _, _ = calc_wacc(info, inc, bal)
        if wacc is None or fcf_val is None or shares == 0: return None
        w    = wacc/100
        debt = _v(_row(bal, ["Long Term Debt"])) or 0
        cash = _v(_row(bal, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"])) or 0
        disc_rates = [w-0.01, w-0.005, w, w+0.005, w+0.01]
        term_rates = [0.015, 0.020, 0.025, 0.030, 0.035]
        g_near = 0.08
        mat = []
        for tg in term_rates:
            row = []
            for dr in disc_rates:
                if dr <= tg or dr <= 0: row.append(None); continue
                npv = sum(fcf_val*(1+g_near)**t/(1+dr)**t for t in range(1, 11))
                tv  = fcf_val*(1+g_near)**10*(1+tg)/(dr-tg)/(1+dr)**10
                row.append(round((npv+tv+cash-debt)/shares, 2))
            mat.append(row)
        return {"matrix": mat,
                "rows": [f"TG {tg*100:.1f}%" for tg in term_rates],
                "cols": [f"DR {dr*100:.1f}%" for dr in disc_rates]}
    except Exception:
        return None


def calc_ev_ebitda(info, inc, bal, cf):
    try:
        mc   = info.get("marketCap") or 0
        ltd  = _v(_row(bal, ["Long Term Debt"])) or 0
        std  = _v(_row(bal, ["Current Debt", "Short Term Debt"])) or 0
        cash = _v(_row(bal, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"])) or 0
        ev   = mc + ltd + std - cash
        ebit = _v(_row(inc, ["EBIT", "Operating Income"])) or 0
        dep  = _v(_row(cf,  ["Depreciation", "Depreciation And Amortization"])) or 0
        ebitda   = ebit + dep
        net_debt = ltd + std - cash
        return {
            "ev":       ev,
            "ebitda":   ebitda,
            "ev_ebitda":  round(ev/ebitda, 2) if ebitda > 0 else None,
            "net_debt":   net_debt,
            "nd_ebitda":  round(net_debt/ebitda, 2) if ebitda > 0 else None,
        }
    except Exception:
        return {}
