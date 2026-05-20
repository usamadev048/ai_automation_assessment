from decimal import Decimal

from app.models import Account, Client, Report, ReportBalance, db
from app.services.calculations import compute_report_totals


SPECIAL_FIELDS = ("private_reserve_balance", "schwab_investment_balance", "trust_zillow_value")


def get_balance_map(report: Report) -> dict[str, str | float]:
    result: dict[str, str | float] = {}
    for b in report.balances:
        if b.account_id:
            result[f"account_{b.account_id}"] = float(b.amount or 0)
        else:
            result[b.field_key] = float(b.amount or 0)
    return result


def set_balance(report_id: int, account_id: int | None, field_key: str, amount) -> None:
    field_key = field_key or ""
    existing = ReportBalance.query.filter_by(
        report_id=report_id, account_id=account_id, field_key=field_key
    ).first()
    if amount is None or amount == "":
        if existing:
            db.session.delete(existing)
        return
    val = Decimal(str(amount))
    if existing:
        existing.amount = val
    else:
        db.session.add(
            ReportBalance(
                report_id=report_id,
                account_id=account_id,
                field_key=field_key,
                amount=val,
            )
        )


def get_previous_balances(client_id: int, report: Report) -> dict:
    """Return balances from the most recent prior report."""
    prev = (
        Report.query.filter(
            Report.client_id == client_id,
            Report.id != report.id,
            db.or_(
                Report.year < report.year,
                db.and_(Report.year == report.year, Report.quarter < report.quarter),
            ),
        )
        .order_by(Report.year.desc(), Report.quarter.desc())
        .first()
    )
    if not prev:
        return {}
    return get_balance_map(prev)


def build_accounts_list(client: Client) -> list[dict]:
    accounts = (
        Account.query.filter_by(client_id=client.id).order_by(Account.sort_order, Account.id).all()
    )
    return [
        {
            "id": a.id,
            "owner": a.owner,
            "category": a.category,
            "account_type": a.account_type,
            "label": a.label or a.account_type,
            "last_four": a.last_four,
            "interest_rate": float(a.interest_rate) if a.interest_rate else None,
        }
        for a in accounts
    ]


def get_report_totals(report: Report) -> dict:
    client = report.client
    balances = get_balance_map(report)
    accounts = build_accounts_list(client)
    inflow = report.monthly_inflow if report.monthly_inflow is not None else client.monthly_inflow
    outflow = (
        report.monthly_outflow if report.monthly_outflow is not None else client.monthly_outflow
    )
    return compute_report_totals(
        monthly_inflow=inflow,
        monthly_outflow=outflow,
        insurance_deductibles=client.insurance_deductibles,
        accounts=accounts,
        balances=balances,
        trust_value=balances.get("trust_zillow_value", 0),
    )


def get_required_fields(client: Client) -> list[dict]:
    fields = [
        {"key": "private_reserve_balance", "label": "Private Reserve Balance", "account_id": None},
        {
            "key": "schwab_investment_balance",
            "label": "Schwab / Investment Balance",
            "account_id": None,
        },
        {"key": "trust_zillow_value", "label": "Trust / Zillow Home Value", "account_id": None},
    ]
    for acct in Account.query.filter_by(client_id=client.id).order_by(Account.sort_order).all():
        fields.append(
            {
                "key": f"account_{acct.id}",
                "label": f"{acct.label or acct.account_type} Balance",
                "account_id": acct.id,
            }
        )
    return fields


def validate_report_complete(report: Report) -> list[str]:
    missing = []
    balances = get_balance_map(report)
    for field in get_required_fields(report.client):
        key = field["key"]
        if key not in balances or balances[key] == "":
            missing.append(field["label"])
    return missing
