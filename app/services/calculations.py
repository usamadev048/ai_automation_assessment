from decimal import Decimal
from typing import Any


def to_decimal(value: Any) -> Decimal:
    if value is None or value == "":
        return Decimal("0")
    return Decimal(str(value))


def sacs_excess(inflow: Any, outflow: Any) -> Decimal:
    return to_decimal(inflow) - to_decimal(outflow)


def private_reserve_target(monthly_outflow: Any, deductibles: list) -> Decimal:
    base = to_decimal(monthly_outflow) * 6
    deductible_sum = sum(to_decimal(d) for d in deductibles)
    return base + deductible_sum


def sum_balances(balances: list[Decimal]) -> Decimal:
    return sum(balances, Decimal("0"))


def compute_report_totals(
    *,
    monthly_inflow: Any,
    monthly_outflow: Any,
    insurance_deductibles: list,
    accounts: list[dict],
    balances: dict,
    trust_value: Any,
) -> dict:
    """Compute all SACS and TCC totals from account structure and balance map."""
    inflow = to_decimal(monthly_inflow)
    outflow = to_decimal(monthly_outflow)
    excess = sacs_excess(inflow, outflow)
    target = private_reserve_target(outflow, insurance_deductibles)

    c1_ret: list[Decimal] = []
    c2_ret: list[Decimal] = []
    non_ret: list[Decimal] = []
    liabilities: list[Decimal] = []
    trust = to_decimal(trust_value)

    for acct in accounts:
        acct_id = acct["id"]
        bal = to_decimal(balances.get(f"account_{acct_id}", 0))
        category = acct["category"]
        owner = acct["owner"]

        if category == "retirement":
            if owner == "client1":
                c1_ret.append(bal)
            elif owner == "client2":
                c2_ret.append(bal)
        elif category == "non_retirement":
            non_ret.append(bal)
        elif category == "liability":
            liabilities.append(bal)

    c1_total = sum_balances(c1_ret)
    c2_total = sum_balances(c2_ret)
    non_ret_total = sum_balances(non_ret)
    liabilities_total = sum_balances(liabilities)
    grand_total = c1_total + c2_total + non_ret_total + trust

    return {
        "sacs": {
            "inflow": float(inflow),
            "outflow": float(outflow),
            "excess": float(excess),
            "private_reserve_target": float(target),
            "private_reserve_balance": float(to_decimal(balances.get("private_reserve_balance", 0))),
            "schwab_investment_balance": float(
                to_decimal(balances.get("schwab_investment_balance", 0))
            ),
        },
        "tcc": {
            "client1_retirement_total": float(c1_total),
            "client2_retirement_total": float(c2_total),
            "non_retirement_total": float(non_ret_total),
            "trust_value": float(trust),
            "grand_total_net_worth": float(grand_total),
            "liabilities_total": float(liabilities_total),
        },
    }
