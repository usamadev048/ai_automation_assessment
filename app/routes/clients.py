from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.models import Account, Client, Report, db

bp = Blueprint("clients", __name__)


def _parse_accounts(form) -> list[dict]:
    owners = form.getlist("acct_owner[]")
    categories = form.getlist("acct_category[]")
    types = form.getlist("acct_type[]")
    labels = form.getlist("acct_label[]")
    last_fours = form.getlist("acct_last_four[]")
    rates = form.getlist("acct_interest_rate[]")
    accounts = []
    for i, owner in enumerate(owners):
        if not owner:
            continue
        rate = rates[i] if i < len(rates) and rates[i] else None
        accounts.append(
            {
                "owner": owner,
                "category": categories[i] if i < len(categories) else "non_retirement",
                "account_type": types[i] if i < len(types) else "Account",
                "label": labels[i] if i < len(labels) else "",
                "last_four": last_fours[i] if i < len(last_fours) else "",
                "interest_rate": float(rate) if rate else None,
                "sort_order": i,
            }
        )
    return accounts


def _parse_deductibles(form) -> list[float]:
    raw = form.getlist("deductible[]")
    return [float(v) for v in raw if v.strip()]


@bp.route("/")
def index():
    clients = Client.query.order_by(Client.display_name).all()
    client_data = []
    for c in clients:
        last_report = (
            Report.query.filter_by(client_id=c.id)
            .order_by(Report.year.desc(), Report.quarter.desc())
            .first()
        )
        last_label = None
        if last_report:
            last_label = f"Q{last_report.quarter} {last_report.year}"
        client_data.append({"client": c, "last_report": last_label})
    return render_template("clients/index.html", clients=client_data)


@bp.route("/clients/new", methods=["GET", "POST"])
def new_client():
    if request.method == "POST":
        return _save_client(None)
    return render_template("clients/form.html", client=None, accounts=[])


@bp.route("/clients/<int:client_id>")
def view_client(client_id):
    client = Client.query.get_or_404(client_id)
    reports = (
        Report.query.filter_by(client_id=client_id)
        .order_by(Report.year.desc(), Report.quarter.desc())
        .all()
    )
    return render_template("clients/view.html", client=client, reports=reports)


@bp.route("/clients/<int:client_id>/edit", methods=["GET", "POST"])
def edit_client(client_id):
    client = Client.query.get_or_404(client_id)
    if request.method == "POST":
        return _save_client(client)
    accounts = Account.query.filter_by(client_id=client_id).order_by(Account.sort_order).all()
    return render_template("clients/form.html", client=client, accounts=accounts)


def _save_client(client: Client | None):
    display_name = request.form.get("display_name", "").strip()
    if not display_name:
        flash("Display name is required.", "error")
        return redirect(request.url)

    ssn1 = request.form.get("client1_ssn_last4", "").strip()
    if len(ssn1) != 4 or not ssn1.isdigit():
        flash("Client 1 SSN last 4 must be exactly 4 digits.", "error")
        return redirect(request.url)

    if client is None:
        client = Client()
        db.session.add(client)

    client.display_name = display_name
    client.client1_name = request.form.get("client1_name", "").strip()
    client.client1_dob = request.form.get("client1_dob", "").strip()
    client.client1_ssn_last4 = ssn1

    if request.form.get("is_married") == "yes":
        client.client2_name = request.form.get("client2_name", "").strip()
        client.client2_dob = request.form.get("client2_dob", "").strip()
        ssn2 = request.form.get("client2_ssn_last4", "").strip()
        client.client2_ssn_last4 = ssn2 if ssn2 else None
    else:
        client.client2_name = None
        client.client2_dob = None
        client.client2_ssn_last4 = None

    client.monthly_inflow = request.form.get("monthly_inflow", 0)
    client.monthly_outflow = request.form.get("monthly_outflow", 0)
    client.insurance_deductibles = _parse_deductibles(request.form)
    client.trust_property_address = request.form.get("trust_property_address", "").strip()
    client.floor_amount = request.form.get("floor_amount", 1000) or 1000

    db.session.flush()

    Account.query.filter_by(client_id=client.id).delete()
    for acct in _parse_accounts(request.form):
        db.session.add(Account(client_id=client.id, **acct))

    db.session.commit()
    flash("Client saved successfully.", "success")
    return redirect(url_for("clients.view_client", client_id=client.id))


@bp.route("/clients/<int:client_id>/reports", methods=["GET", "POST"])
def new_report(client_id):
    client = Client.query.get_or_404(client_id)
    today = date.today()
    default_quarter = (today.month - 1) // 3 + 1
    default_year = today.year

    if request.method == "POST":
        quarter = int(request.form.get("quarter", default_quarter))
        year = int(request.form.get("year", default_year))
        existing = Report.query.filter_by(
            client_id=client_id, quarter=quarter, year=year
        ).first()
        if existing:
            flash(f"Report for Q{quarter} {year} already exists.", "error")
            return redirect(url_for("reports.edit_report", report_id=existing.id))
        report = Report(
            client_id=client_id,
            quarter=quarter,
            year=year,
            monthly_inflow=client.monthly_inflow,
            monthly_outflow=client.monthly_outflow,
        )
        db.session.add(report)
        db.session.commit()
        flash("Report created. Enter quarterly balances below.", "success")
        return redirect(url_for("reports.edit_report", report_id=report.id))

    return render_template(
        "reports/new.html",
        client=client,
        default_quarter=default_quarter,
        default_year=default_year,
    )
