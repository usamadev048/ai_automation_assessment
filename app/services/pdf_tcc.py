from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from app.models import Account
from app.services.report_data import get_balance_map


def format_currency(value: float) -> str:
    return f"${value:,.0f}"


def _draw_acct_bubble(c, x, y, acct, fill=None):
    r = 0.42 * inch
    fill = fill or colors.HexColor("#e0f2fe")
    c.setFillColor(fill)
    c.setStrokeColor(colors.HexColor("#2563eb"))
    c.circle(x, y, r, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e40af"))
    c.setFont("Helvetica-Bold", 7)
    tw = c.stringWidth(acct["account_type"][:12], "Helvetica-Bold", 7)
    c.drawString(x - tw / 2, y + 6, acct["account_type"][:12])
    c.setFont("Helvetica-Bold", 9)
    amt = format_currency(acct["balance"])
    tw2 = c.stringWidth(amt, "Helvetica-Bold", 9)
    c.drawString(x - tw2 / 2, y - 8, amt)
    c.setFont("Helvetica", 6)
    c.setFillColor(colors.grey)
    last4 = f"••{acct['last_four']}"
    tw3 = c.stringWidth(last4, "Helvetica", 6)
    c.drawString(x - tw3 / 2, y - 20, last4)


def generate_tcc_pdf(report, totals: dict, output_path: Path) -> Path:
    client = report.client
    balances = get_balance_map(report)
    accounts = Account.query.filter_by(client_id=client.id).order_by(Account.sort_order).all()
    tcc = totals["tcc"]
    report_date = date.today().strftime("%B %d, %Y")

    def enrich(acct_list):
        return [
            {
                "account_type": a.account_type,
                "last_four": a.last_four or "----",
                "balance": balances.get(f"account_{a.id}", 0),
                "interest_rate": float(a.interest_rate) if a.interest_rate else None,
            }
            for a in acct_list
        ]

    c1_ret = enrich([a for a in accounts if a.category == "retirement" and a.owner == "client1"])
    c2_ret = enrich([a for a in accounts if a.category == "retirement" and a.owner == "client2"])
    non_ret = enrich([a for a in accounts if a.category == "non_retirement"])
    liabilities = enrich([a for a in accounts if a.category == "liability"])

    c = canvas.Canvas(str(output_path), pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.setFillColor(colors.HexColor("#2563eb"))
    c.drawCentredString(width / 2, height - 0.55 * inch, "Total Client Chart (TCC)")
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.grey)
    c.drawCentredString(
        width / 2,
        height - 0.75 * inch,
        f"{client.display_name} — {report_date} — Q{report.quarter} {report.year}",
    )

    # Client info bubbles
    y_info = height - 1.15 * inch
    c.setFillColor(colors.HexColor("#16a34a"))
    c.roundRect(0.5 * inch, y_info, 3.2 * inch, 0.45 * inch, 10, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(0.65 * inch, y_info + 18, client.client1_name)
    c.setFont("Helvetica", 7)
    c.drawString(
        0.65 * inch,
        y_info + 6,
        f"Age {client.client1_age} · DOB {client.client1_dob} · SSN ••••{client.client1_ssn_last4}",
    )

    if client.is_married:
        c.setFillColor(colors.HexColor("#16a34a"))
        c.roundRect(4.0 * inch, y_info, 3.2 * inch, 0.45 * inch, 10, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(4.15 * inch, y_info + 18, client.client2_name)
        c.setFont("Helvetica", 7)
        c.drawString(
            4.15 * inch,
            y_info + 6,
            f"Age {client.client2_age} · DOB {client.client2_dob} · SSN ••••{client.client2_ssn_last4}",
        )

    def draw_zone(title, items, start_x, start_y, cols=4):
        c.setFillColor(colors.HexColor("#2563eb"))
        c.setFont("Helvetica-Bold", 8)
        c.drawString(start_x, start_y, title.upper())
        x, y = start_x + 0.35 * inch, start_y - 0.55 * inch
        for i, item in enumerate(items[:6]):
            fill = colors.HexColor("#fee2e2") if "liab" in title.lower() else None
            _draw_acct_bubble(c, x, y, item, fill=fill)
            if (i + 1) % cols == 0:
                x = start_x + 0.35 * inch
                y -= 1.1 * inch
            else:
                x += 1.15 * inch
        return start_y - 1.3 * inch - (max(0, (len(items) - 1) // cols)) * 1.1 * inch

    y = height - 1.85 * inch
    y = draw_zone("Client 1 — Retirement", c1_ret, 0.5 * inch, y)
    if client.is_married:
        y = draw_zone("Client 2 — Retirement", c2_ret, 0.5 * inch, y)

    # Trust center
    c.setFillColor(colors.HexColor("#dbeafe"))
    c.setStrokeColor(colors.HexColor("#2563eb"))
    c.roundRect(2.8 * inch, y - 0.9 * inch, 2.4 * inch, 0.85 * inch, 8, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#2563eb"))
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(4.0 * inch, y - 0.25 * inch, "TRUST")
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.black)
    addr = (client.trust_property_address or "Trust Property")[:40]
    c.drawCentredString(4.0 * inch, y - 0.45 * inch, addr)
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.HexColor("#1e40af"))
    c.drawCentredString(4.0 * inch, y - 0.7 * inch, format_currency(tcc["trust_value"]))

    y -= 1.2 * inch
    y = draw_zone("Non-Retirement", non_ret, 0.5 * inch, y)
    draw_zone("Liabilities (separate)", liabilities, 0.5 * inch, y)

    # Summary boxes
    sy = 1.4 * inch
    boxes = [
        ("C1 Retirement", tcc["client1_retirement_total"], colors.HexColor("#94a3b8")),
        ("C2 Retirement", tcc["client2_retirement_total"], colors.HexColor("#94a3b8")),
        ("Non-Retirement", tcc["non_retirement_total"], colors.HexColor("#94a3b8")),
        ("Grand Total", tcc["grand_total_net_worth"], colors.HexColor("#1e40af")),
        ("Liabilities", tcc["liabilities_total"], colors.HexColor("#dc2626")),
    ]
    bx = 0.4 * inch
    bw = (width - 0.8 * inch) / len(boxes) - 0.08 * inch
    for label, val, bg in boxes:
        c.setFillColor(bg)
        c.roundRect(bx, sy, bw, 0.65 * inch, 6, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica", 6)
        c.drawCentredString(bx + bw / 2, sy + 0.45 * inch, label.upper())
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(bx + bw / 2, sy + 0.18 * inch, format_currency(val))
        bx += bw + 0.08 * inch

    c.save()
    return output_path
