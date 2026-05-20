from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


def format_currency(value: float) -> str:
    return f"${value:,.0f}"


def _draw_circle(c, x, y, r, fill_color, label, amount, sub=""):
    c.setFillColor(fill_color)
    c.circle(x, y, r, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11)
    tw = c.stringWidth(label, "Helvetica-Bold", 11)
    c.drawString(x - tw / 2, y + 8, label)
    c.setFont("Helvetica-Bold", 14)
    amt = format_currency(amount)
    tw2 = c.stringWidth(amt, "Helvetica-Bold", 14)
    c.drawString(x - tw2 / 2, y - 10, amt)
    if sub:
        c.setFont("Helvetica", 8)
        tw3 = c.stringWidth(sub, "Helvetica", 8)
        c.drawString(x - tw3 / 2, y - 26, sub)


def generate_sacs_pdf(report, totals: dict, output_path: Path) -> Path:
    client = report.client
    sacs = totals["sacs"]
    report_date = date.today().strftime("%B %d, %Y")

    c = canvas.Canvas(str(output_path), pagesize=letter)
    width, height = letter

    # Page 1 — cashflow diagram
    c.setFont("Helvetica-Bold", 18)
    c.setFillColor(colors.HexColor("#2563eb"))
    c.drawCentredString(width / 2, height - 0.6 * inch, "Simple Automated Cash Flow System (SACS)")
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.grey)
    c.drawCentredString(width / 2, height - 0.85 * inch, f"{client.display_name} — {report_date}")

    cy = height / 2
    _draw_circle(c, 1.5 * inch, cy, 0.75 * inch, colors.HexColor("#16a34a"), "Inflow", sacs["inflow"], "/ month")
    _draw_circle(c, width / 2, cy, 0.75 * inch, colors.HexColor("#dc2626"), "Outflow", sacs["outflow"], "/ month")

    c.setFillColor(colors.HexColor("#2563eb"))
    c.setFont("Helvetica-Bold", 20)
    c.drawString(3.5 * inch, cy + 5, "→")
    c.drawString(5.8 * inch, cy + 5, "→")
    c.setFont("Helvetica", 9)
    c.drawString(4.8 * inch, cy + 1.1 * inch, f"Excess: {format_currency(sacs['excess'])}/mo")

    # Private reserve as rounded rect
    rx, ry, rw, rh = 6.2 * inch, cy - 0.55 * inch, 1.6 * inch, 1.1 * inch
    c.setFillColor(colors.HexColor("#2563eb"))
    c.roundRect(rx, ry, rw, rh, 12, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(rx + rw / 2, ry + rh - 28, "Private Reserve")
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(rx + rw / 2, ry + rh / 2 - 5, format_currency(sacs["excess"]))
    c.setFont("Helvetica", 8)
    c.drawCentredString(rx + rw / 2, ry + 12, "monthly excess")

    c.showPage()

    # Page 2 — account details
    c.setFont("Helvetica-Bold", 16)
    c.setFillColor(colors.HexColor("#2563eb"))
    c.drawString(0.75 * inch, height - 0.75 * inch, "SACS — Account Details")
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.grey)
    c.drawString(0.75 * inch, height - inch, f"{client.display_name} — Q{report.quarter} {report.year}")

    y = height - 1.6 * inch
    sections = [
        ("Private Reserve", [
            ("Current Balance", sacs["private_reserve_balance"]),
            ("Target Savings", sacs["private_reserve_target"]),
        ]),
        ("Investment Account", [
            ("Schwab / Investment Balance", sacs["schwab_investment_balance"]),
        ]),
        ("Monthly Summary", [
            ("Inflow", sacs["inflow"]),
            ("Outflow", sacs["outflow"]),
            ("Monthly Excess", sacs["excess"]),
        ]),
    ]

    for title, rows in sections:
        c.setFillColor(colors.HexColor("#f1f5f9"))
        c.rect(0.75 * inch, y - 0.9 * inch, width - 1.5 * inch, 0.85 * inch, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#2563eb"))
        c.setFont("Helvetica-Bold", 12)
        c.drawString(0.9 * inch, y - 0.2 * inch, title)
        c.setFillColor(colors.black)
        c.setFont("Helvetica", 10)
        row_y = y - 0.45 * inch
        for label, val in rows:
            c.drawString(0.9 * inch, row_y, label)
            c.drawRightString(width - 0.9 * inch, row_y, format_currency(val))
            row_y -= 16
        y -= 1.2 * inch

    c.save()
    return output_path
