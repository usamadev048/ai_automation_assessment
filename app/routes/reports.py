from datetime import datetime, timezone

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from app.models import Account, Client, Report, db
from app.services.report_data import (
    build_accounts_list,
    get_balance_map,
    get_previous_balances,
    get_report_totals,
    get_required_fields,
    set_balance,
    validate_report_complete,
)

bp = Blueprint("reports", __name__)


@bp.route("/reports/<int:report_id>")
def edit_report(report_id):
    report = Report.query.get_or_404(report_id)
    client = report.client
    accounts = Account.query.filter_by(client_id=client.id).order_by(Account.sort_order).all()
    balances = get_balance_map(report)
    previous = get_previous_balances(client.id, report)
    totals = get_report_totals(report)
    required = get_required_fields(client)

    return render_template(
        "reports/form.html",
        report=report,
        client=client,
        accounts=accounts,
        balances=balances,
        previous=previous,
        totals=totals,
        required=required,
        readonly=report.status == "complete",
    )


@bp.route("/api/reports/<int:report_id>/balances", methods=["PATCH"])
def patch_balance(report_id):
    report = Report.query.get_or_404(report_id)
    if report.status == "complete":
        return jsonify({"error": "Report is complete and cannot be edited."}), 400

    data = request.get_json() or {}
    account_id = data.get("account_id")
    field_key = data.get("field_key", "")
    amount = data.get("amount")

    if account_id:
        set_balance(report_id, int(account_id), "", amount)
    else:
        set_balance(report_id, None, field_key, amount)

    if "monthly_inflow" in data:
        report.monthly_inflow = data["monthly_inflow"] or report.client.monthly_inflow
    if "monthly_outflow" in data:
        report.monthly_outflow = data["monthly_outflow"] or report.client.monthly_outflow

    db.session.commit()
    totals = get_report_totals(report)
    return jsonify({"ok": True, "totals": totals})


@bp.route("/api/reports/<int:report_id>/totals")
def api_totals(report_id):
    report = Report.query.get_or_404(report_id)
    return jsonify(get_report_totals(report))


@bp.route("/reports/<int:report_id>/complete", methods=["POST"])
def complete_report(report_id):
    report = Report.query.get_or_404(report_id)
    missing = validate_report_complete(report)
    if missing:
        flash(f"Missing required fields: {', '.join(missing)}", "error")
        return redirect(url_for("reports.edit_report", report_id=report_id))

    report.status = "complete"
    report.completed_at = datetime.now(timezone.utc)
    db.session.commit()
    flash("Report completed. You can now download PDFs.", "success")
    return redirect(url_for("reports.edit_report", report_id=report_id))


@bp.route("/reports/<int:report_id>/reopen", methods=["POST"])
def reopen_report(report_id):
    report = Report.query.get_or_404(report_id)
    report.status = "draft"
    report.completed_at = None
    db.session.commit()
    flash("Report reopened for editing.", "success")
    return redirect(url_for("reports.edit_report", report_id=report_id))
