"""Seed demo data for assessment demo walkthrough."""

from app import create_app
from app.models import Account, Client, Report, ReportBalance, db


def seed():
    app = create_app()
    with app.app_context():
        if Client.query.filter_by(display_name="Sample Family").first():
            print("Demo data already exists. Skipping seed.")
            return

        client = Client(
            display_name="Sample Family",
            client1_name="John Sample",
            client1_dob="1965-03-15",
            client1_ssn_last4="1234",
            client2_name="Jane Sample",
            client2_dob="1968-07-22",
            client2_ssn_last4="5678",
            monthly_inflow=15000,
            monthly_outflow=11000,
            trust_property_address="123 Peachtree St, Atlanta, GA 30309",
            floor_amount=1000,
        )
        client.insurance_deductibles = [500, 1000, 2500]
        db.session.add(client)
        db.session.flush()

        accounts = [
            Account(
                client_id=client.id,
                owner="client1",
                category="retirement",
                account_type="IRA",
                label="John IRA",
                last_four="1111",
                sort_order=0,
            ),
            Account(
                client_id=client.id,
                owner="client1",
                category="retirement",
                account_type="Roth IRA",
                label="John Roth",
                last_four="2222",
                sort_order=1,
            ),
            Account(
                client_id=client.id,
                owner="client2",
                category="retirement",
                account_type="401k",
                label="Jane 401k",
                last_four="3333",
                sort_order=2,
            ),
            Account(
                client_id=client.id,
                owner="joint",
                category="non_retirement",
                account_type="Brokerage",
                label="Joint Schwab",
                last_four="4444",
                sort_order=3,
            ),
            Account(
                client_id=client.id,
                owner="joint",
                category="non_retirement",
                account_type="Checking",
                label="Pinnacle Checking",
                last_four="5555",
                sort_order=4,
            ),
            Account(
                client_id=client.id,
                owner="joint",
                category="liability",
                account_type="Mortgage",
                label="Home Mortgage",
                last_four="6666",
                interest_rate=3.25,
                sort_order=5,
            ),
        ]
        for a in accounts:
            db.session.add(a)
        db.session.flush()

        report = Report(
            client_id=client.id,
            quarter=1,
            year=2026,
            status="complete",
            monthly_inflow=15000,
            monthly_outflow=11000,
        )
        from datetime import datetime, timezone

        report.completed_at = datetime.now(timezone.utc)
        db.session.add(report)
        db.session.flush()

        balance_data = {
            "private_reserve_balance": 85000,
            "schwab_investment_balance": 320000,
            "trust_zillow_value": 875000,
        }
        for key, amount in balance_data.items():
            db.session.add(
                ReportBalance(report_id=report.id, field_key=key, amount=amount)
            )

        acct_balances = {
            accounts[0].id: 125000,
            accounts[1].id: 98000,
            accounts[2].id: 245000,
            accounts[3].id: 520000,
            accounts[4].id: 45000,
            accounts[5].id: 285000,
        }
        for acct_id, amount in acct_balances.items():
            db.session.add(
                ReportBalance(report_id=report.id, account_id=acct_id, amount=amount)
            )

        db.session.commit()
        print("Seeded demo client 'Sample Family' with Q1 2026 complete report.")
        print("Run: python run.py  then open http://127.0.0.1:5001")


if __name__ == "__main__":
    seed()
