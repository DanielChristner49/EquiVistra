"""ReportLab-based institutional tear-sheet PDF builder."""

from __future__ import annotations

import io
from datetime import datetime

from equivista.core.formatting import fmt_dollar, fmt_pct, fmt_x
from equivista.models.analyst_note import gen_analyst_note


def build_pdf(all_data: dict) -> bytes:
    try:
        from reportlab.lib.pagesizes import A4, landscape  # noqa: F401
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                        Paragraph, Spacer, HRFlowable, PageBreak)
        from reportlab.lib.styles import ParagraphStyle

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                leftMargin=1.5*cm, rightMargin=1.5*cm,
                                topMargin=1.5*cm, bottomMargin=1.5*cm)
        amber = colors.HexColor("#0A3D91"); green = colors.HexColor("#00873E")
        red_c = colors.HexColor("#D32F2F"); grey  = colors.HexColor("#718096")
        light = colors.HexColor("#CCCCCC")

        T  = ParagraphStyle("T",  fontSize=18, textColor=amber, fontName="Helvetica-Bold", spaceAfter=4)
        S  = ParagraphStyle("S",  fontSize=8,  textColor=grey,  spaceAfter=10)
        H2 = ParagraphStyle("H2", fontSize=12, textColor=amber, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=5)
        H3 = ParagraphStyle("H3", fontSize=10, textColor=light, fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=3)
        G  = ParagraphStyle("G",  fontSize=9,  textColor=green, fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=3)
        R  = ParagraphStyle("R",  fontSize=9,  textColor=red_c, fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=3)
        BL = ParagraphStyle("BL", fontSize=8,  textColor=light, leftIndent=10, spaceAfter=3)

        def make_table(data, col_widths=None):
            ts = TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#111111")),
                ("TEXTCOLOR",  (0,0), (-1,0), amber),
                ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
                ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#0a0a0a")),
                ("TEXTCOLOR",  (0,1), (-1,-1), light),
                ("FONTSIZE",   (0,0), (-1,-1), 8),
                ("GRID",       (0,0), (-1,-1), 0.5, colors.HexColor("#1e1e1e")),
                ("ROWBACKGROUNDS", (0,1), (-1,-1),
                 [colors.HexColor("#0a0a0a"), colors.HexColor("#111111")]),
            ])
            t = Table(data, colWidths=col_widths)
            t.setStyle(ts)
            return t

        story = []
        story.append(Paragraph("EquiVista Ultra — Institutional Tear Sheet", T))
        story.append(Paragraph(
            f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  "
            f"Tickers: {', '.join(all_data.keys())}  |  Not investment advice.", S))
        story.append(HRFlowable(width="100%", thickness=1, color=amber))

        for tk, d in all_data.items():
            info = d.get("info", {}); m = d.get("metrics", {})
            ev   = m.get("ev_ebitda_data", {})
            theses, risks = gen_analyst_note(info, m)
            story.append(Spacer(1, 0.3*cm))
            story.append(Paragraph(f"{tk} — {info.get('longName', tk)}", H2))
            story.append(Paragraph(
                f"{info.get('sector','N/A')} | {info.get('exchange','N/A')} | "
                f"Price: ${info.get('currentPrice','N/A')} | Cap: {fmt_dollar(info.get('marketCap'))}", H3))

            kpi = [
                ["Metric","Value","Metric","Value","Metric","Value"],
                ["P/E", f"{info.get('trailingPE','N/A')}",
                 "EV/EBITDA", fmt_x(ev.get("ev_ebitda")),
                 "Net Debt/EBITDA", fmt_x(ev.get("nd_ebitda"))],
                ["ROIC", fmt_pct(m.get("roic")),
                 "WACC", fmt_pct(m.get("wacc")),
                 "ROIC-WACC", fmt_pct(round((m.get("roic") or 0)-(m.get("wacc") or 0),1))],
                ["Altman Z", str(m.get("z","N/A")),
                 "Beneish M", str(m.get("m","N/A")),
                 "Sloan Ratio", str(m.get("sloan","N/A"))],
                ["Piotroski F", f"{m.get('f','N/A')}/9",
                 "EPV/Share", f"${m.get('epv','N/A')}",
                 "Implied Growth", fmt_pct(m.get("implied_g"))],
            ]
            story.append(make_table(kpi, ["16%","16%","16%","16%","16%","16%"]))
            story.append(Spacer(1, 0.2*cm))
            story.append(Paragraph("Investment Thesis", G))
            for t_line in theses:
                story.append(Paragraph(f"• {t_line}", BL))
            story.append(Paragraph("Critical Risks", R))
            for r_line in risks:
                story.append(Paragraph(f"• {r_line}", BL))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#1e1e1e")))

        story.append(PageBreak())
        story.append(Paragraph("Full Metrics Audit — All Tickers", T))
        story.append(Paragraph("Detailed quantitative breakdown for compliance and audit purposes.", S))
        story.append(HRFlowable(width="100%", thickness=1, color=amber))

        all_rows = [["Ticker","Sector","ROIC%","WACC%","Z-Score","M-Score","Sloan","F-Score","EV/EBITDA","ND/EBITDA"]]
        for tk, d in all_data.items():
            info = d.get("info", {}); m = d.get("metrics", {}); ev = m.get("ev_ebitda_data", {})
            all_rows.append([
                tk, (info.get("sector","N/A") or "N/A")[:18],
                fmt_pct(m.get("roic")), fmt_pct(m.get("wacc")),
                str(m.get("z","N/A")), str(m.get("m","N/A")),
                str(m.get("sloan","N/A")), f"{m.get('f','N/A')}/9",
                fmt_x(ev.get("ev_ebitda")), fmt_x(ev.get("nd_ebitda")),
            ])
        story.append(make_table(all_rows))
        doc.build(story)
        return buf.getvalue()
    except Exception:
        return b""
