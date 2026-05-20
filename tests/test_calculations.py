from decimal import Decimal

import pytest

from app.services.calculations import (
    compute_report_totals,
    private_reserve_target,
    sacs_excess,
)


def test_sacs_excess():
    assert sacs_excess(15000, 11000) == Decimal("4000")


def test_private_reserve_target():
    assert private_reserve_target(11000, [500, 1000]) == Decimal("67500")


def test_single_client_retirement_totals():
    accounts = [
        {"id": 1, "owner": "client1", "category": "retirement"},
        {"id": 2, "owner": "client1", "category": "retirement"},
        {"id": 3, "owner": "joint", "category": "non_retirement"},
    ]
    balances = {
        "account_1": 11000,
        "account_2": 15000,
        "account_3": 50000,
        "trust_zillow_value": 450000,
        "private_reserve_balance": 25000,
        "schwab_investment_balance": 75000,
    }
    totals = compute_report_totals(
        monthly_inflow=15000,
        monthly_outflow=11000,
        insurance_deductibles=[500, 1000],
        accounts=accounts,
        balances=balances,
        trust_value=450000,
    )
    assert totals["sacs"]["excess"] == 4000
    assert totals["sacs"]["private_reserve_target"] == 67500
    assert totals["tcc"]["client1_retirement_total"] == 26000
    assert totals["tcc"]["client2_retirement_total"] == 0
    assert totals["tcc"]["non_retirement_total"] == 50000
    assert totals["tcc"]["trust_value"] == 450000
    assert totals["tcc"]["grand_total_net_worth"] == 526000


def test_married_client2_retirement():
    accounts = [
        {"id": 1, "owner": "client1", "category": "retirement"},
        {"id": 2, "owner": "client2", "category": "retirement"},
    ]
    balances = {"account_1": 10000, "account_2": 20000, "trust_zillow_value": 0}
    totals = compute_report_totals(
        monthly_inflow=10000,
        monthly_outflow=8000,
        insurance_deductibles=[],
        accounts=accounts,
        balances=balances,
        trust_value=0,
    )
    assert totals["tcc"]["client1_retirement_total"] == 10000
    assert totals["tcc"]["client2_retirement_total"] == 20000


def test_liabilities_not_subtracted_from_net_worth():
    accounts = [
        {"id": 1, "owner": "joint", "category": "non_retirement"},
        {"id": 2, "owner": "joint", "category": "liability"},
    ]
    balances = {"account_1": 100000, "account_2": 200000, "trust_zillow_value": 300000}
    totals = compute_report_totals(
        monthly_inflow=5000,
        monthly_outflow=4000,
        insurance_deductibles=[],
        accounts=accounts,
        balances=balances,
        trust_value=300000,
    )
    assert totals["tcc"]["grand_total_net_worth"] == 400000
    assert totals["tcc"]["liabilities_total"] == 200000


def test_trust_excluded_from_non_retirement():
    accounts = [
        {"id": 1, "owner": "joint", "category": "non_retirement"},
    ]
    balances = {"account_1": 75000, "trust_zillow_value": 450000}
    totals = compute_report_totals(
        monthly_inflow=10000,
        monthly_outflow=8000,
        insurance_deductibles=[],
        accounts=accounts,
        balances=balances,
        trust_value=450000,
    )
    assert totals["tcc"]["non_retirement_total"] == 75000
    assert totals["tcc"]["grand_total_net_worth"] == 525000
