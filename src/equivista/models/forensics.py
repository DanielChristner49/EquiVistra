"""Forensic-quality scoring: Altman Z, Beneish M, Sloan, Piotroski."""

from __future__ import annotations

from equivista.core.series import _row, _v


def calc_altman_z(info, bal, inc):
    try:
        ta   = _v(_row(bal, ["Total Assets"]))
        tl   = _v(_row(bal, ["Total Liabilities Net Minority Interest", "Total Liabilities"]))
        ca   = _v(_row(bal, ["Current Assets", "Total Current Assets"]))
        cl   = _v(_row(bal, ["Current Liabilities", "Total Current Liabilities"]))
        re   = _v(_row(bal, ["Retained Earnings"]))
        ebit = _v(_row(inc, ["EBIT", "Operating Income"]))
        rev  = _v(_row(inc, ["Total Revenue"]))
        mc   = info.get("marketCap")
        if None in (ta, tl, ca, cl, ebit, rev, mc) or ta == 0:
            return None, {}
        wc = ca - cl
        x1, x2 = wc / ta, (re or 0) / ta
        x3, x4  = ebit / ta, mc / max(tl, 1)
        x5 = rev / ta
        z = 1.2*x1 + 1.4*x2 + 3.3*x3 + 0.6*x4 + 1.0*x5
        return round(z, 2), {"X1 WC/TA": round(x1,3), "X2 RE/TA": round(x2,3),
                              "X3 EBIT/TA": round(x3,3), "X4 MC/TL": round(x4,3),
                              "X5 Rev/TA": round(x5,3)}
    except Exception:
        return None, {}


def calc_beneish_m(inc, bal, cf):
    try:
        rev0  = _v(_row(inc, ["Total Revenue"]), 0)
        rev1  = _v(_row(inc, ["Total Revenue"]), 1)
        cogs0 = _v(_row(inc, ["Cost Of Revenue"]), 0)
        cogs1 = _v(_row(inc, ["Cost Of Revenue"]), 1)
        ar0   = _v(_row(bal, ["Net Receivables", "Accounts Receivable"]), 0)
        ar1   = _v(_row(bal, ["Net Receivables", "Accounts Receivable"]), 1)
        ta0   = _v(_row(bal, ["Total Assets"]), 0)
        ta1   = _v(_row(bal, ["Total Assets"]), 1)
        ppe0  = _v(_row(bal, ["Net PPE", "Property Plant Equipment"]), 0)
        ppe1  = _v(_row(bal, ["Net PPE", "Property Plant Equipment"]), 1)
        dep0  = _v(_row(cf,  ["Depreciation", "Depreciation And Amortization"]), 0)
        dep1  = _v(_row(cf,  ["Depreciation", "Depreciation And Amortization"]), 1)
        sga0  = _v(_row(inc, ["Selling General And Administration", "Selling General Administrative"]), 0)
        sga1  = _v(_row(inc, ["Selling General And Administration", "Selling General Administrative"]), 1)
        ltd0  = _v(_row(bal, ["Long Term Debt"]), 0)
        ltd1  = _v(_row(bal, ["Long Term Debt"]), 1)
        ni0   = _v(_row(inc, ["Net Income"]), 0)
        cfo0  = _v(_row(cf,  ["Operating Cash Flow", "Cash Flow From Operations"]), 0)
        if None in (rev0, rev1, ta0, ta1) or rev0 == 0 or rev1 == 0 or ta0 == 0 or ta1 == 0:
            return None, {}
        gm0  = (rev0 - (cogs0 or 0)) / rev0
        gm1  = (rev1 - (cogs1 or 0)) / rev1
        dsri = (ar0/rev0)/(ar1/rev1) if ar0 and ar1 and rev1 else 1.0
        gmi  = gm1/gm0 if gm0 != 0 else 1.0
        ca0  = ta0 - (ppe0 or 0); ca1 = ta1 - (ppe1 or 0)
        aqi  = (1 - ca0/ta0)/(1 - ca1/ta1) if ta1 and ca1 else 1.0
        sgi  = rev0/rev1
        depi = ((dep1/(dep1+(ppe1 or 1)))/(dep0/(dep0+(ppe0 or 1)))) if dep0 and dep1 and ppe0 else 1.0
        sgai = ((sga0 or 0)/rev0)/((sga1 or 0)/rev1) if sga1 and rev1 and sga1 != 0 else 1.0
        tata = ((ni0 or 0)-(cfo0 or 0))/ta0 if ni0 is not None and cfo0 is not None else 0.0
        lvgi = ((ltd0 or 0)/ta0)/((ltd1 or 0)/ta1) if ltd1 and ta1 and ltd1 != 0 else 1.0
        m = -4.84 + 0.920*dsri + 0.528*gmi + 0.404*aqi + 0.892*sgi + 0.115*depi - 0.172*sgai + 4.679*tata - 0.327*lvgi
        return round(m, 3), {"DSRI": round(dsri,3), "GMI": round(gmi,3), "AQI": round(aqi,3),
                              "SGI": round(sgi,3), "DEPI": round(depi,3),
                              "SGAI": round(sgai,3), "TATA": round(tata,3), "LVGI": round(lvgi,3)}
    except Exception:
        return None, {}


def calc_sloan(inc, bal, cf):
    try:
        ni  = _v(_row(inc, ["Net Income"]))
        cfo = _v(_row(cf,  ["Operating Cash Flow", "Cash Flow From Operations"]))
        ta0 = _v(_row(bal, ["Total Assets"]), 0)
        ta1 = _v(_row(bal, ["Total Assets"]), 1)
        if None in (ni, cfo, ta0, ta1) or ta0 == 0:
            return None
        return round((ni - cfo) / ((ta0 + ta1) / 2), 4)
    except Exception:
        return None


def calc_piotroski(info, inc, bal, cf):
    score = 0; details = {}
    try:
        ni0  = _v(_row(inc, ["Net Income"]), 0)
        ta0  = _v(_row(bal, ["Total Assets"]), 0)
        ta1  = _v(_row(bal, ["Total Assets"]), 1)
        ta2  = _v(_row(bal, ["Total Assets"]), 2)
        cfo  = _v(_row(cf,  ["Operating Cash Flow", "Cash Flow From Operations"]))
        ni1  = _v(_row(inc, ["Net Income"]), 1)
        ltd0 = _v(_row(bal, ["Long Term Debt"]), 0)
        ltd1 = _v(_row(bal, ["Long Term Debt"]), 1)
        ca0  = _v(_row(bal, ["Current Assets", "Total Current Assets"]), 0)
        cl0  = _v(_row(bal, ["Current Liabilities", "Total Current Liabilities"]), 0)
        ca1  = _v(_row(bal, ["Current Assets", "Total Current Assets"]), 1)
        cl1  = _v(_row(bal, ["Current Liabilities", "Total Current Liabilities"]), 1)
        gp0  = _v(_row(inc, ["Gross Profit"]), 0)
        gp1  = _v(_row(inc, ["Gross Profit"]), 1)
        rev0 = _v(_row(inc, ["Total Revenue"]), 0)
        rev1 = _v(_row(inc, ["Total Revenue"]), 1)
        sh0  = _v(_row(bal, ["Share Issued"]), 0)
        sh1  = _v(_row(bal, ["Share Issued"]), 1)
        roa0     = (ni0 or 0) / ((ta0+(ta1 or ta0))/2) if ta0 else 0
        roa_prev = (ni1 or 0) / ((ta1+(ta2 or ta1))/2) if ta1 and ta2 else 0
        f1 = 1 if (ni0 or 0)>0 else 0;           score+=f1; details["Profitable"]=f1
        f2 = 1 if (cfo or 0)>0 else 0;           score+=f2; details["Positive CFO"]=f2
        f3 = 1 if roa0>roa_prev else 0;          score+=f3; details["ROA Rising"]=f3
        f4 = 1 if (cfo or 0)>(ni0 or 0) else 0; score+=f4; details["CFO > NI"]=f4
        f5 = 1 if (ltd0 or 0)/(ta0 or 1)<=(ltd1 or 0)/(ta1 or 1) else 0; score+=f5; details["Leverage Down"]=f5
        f6 = 1 if (ca0 or 0)/(cl0 or 1)>(ca1 or 0)/(cl1 or 1) else 0;   score+=f6; details["Liquidity Up"]=f6
        f7 = 1 if (sh0 or 0)<=(sh1 or sh0 or 1) else 0; score+=f7; details["No Dilution"]=f7
        f8 = 1 if (gp0 or 0)/(rev0 or 1)>(gp1 or 0)/(rev1 or 1) else 0; score+=f8; details["Margin Up"]=f8
        f9 = 1 if (rev0 or 0)/(ta0 or 1)>(rev1 or 0)/(ta1 or 1) else 0; score+=f9; details["Asset Turn Up"]=f9
    except Exception:
        pass
    return score, details
