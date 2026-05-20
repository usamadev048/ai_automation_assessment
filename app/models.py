import json
from datetime import date, datetime

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import UniqueConstraint

db = SQLAlchemy()


def compute_age(dob_str: str) -> int | None:
    if not dob_str:
        return None
    try:
        dob = date.fromisoformat(dob_str)
    except ValueError:
        return None
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


class Client(db.Model):
    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)
    display_name = db.Column(db.String(200), nullable=False)

    client1_name = db.Column(db.String(200), nullable=False)
    client1_dob = db.Column(db.String(10), nullable=False)
    client1_ssn_last4 = db.Column(db.String(4), nullable=False)

    client2_name = db.Column(db.String(200))
    client2_dob = db.Column(db.String(10))
    client2_ssn_last4 = db.Column(db.String(4))

    monthly_inflow = db.Column(db.Numeric(12, 2), nullable=False)
    monthly_outflow = db.Column(db.Numeric(12, 2), nullable=False)
    insurance_deductibles_json = db.Column(db.Text, default="[]")
    trust_property_address = db.Column(db.String(500))
    floor_amount = db.Column(db.Numeric(12, 2), default=1000)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    accounts = db.relationship("Account", back_populates="client", cascade="all, delete-orphan")
    reports = db.relationship("Report", back_populates="client", cascade="all, delete-orphan")

    @property
    def insurance_deductibles(self) -> list[float]:
        try:
            return [float(x) for x in json.loads(self.insurance_deductibles_json or "[]")]
        except (json.JSONDecodeError, TypeError, ValueError):
            return []

    @insurance_deductibles.setter
    def insurance_deductibles(self, values: list) -> None:
        self.insurance_deductibles_json = json.dumps([float(v) for v in values if v != ""])

    @property
    def is_married(self) -> bool:
        return bool(self.client2_name)

    @property
    def client1_age(self) -> int | None:
        return compute_age(self.client1_dob)

    @property
    def client2_age(self) -> int | None:
        return compute_age(self.client2_dob) if self.client2_dob else None


class Account(db.Model):
    __tablename__ = "accounts"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"), nullable=False)
    owner = db.Column(db.String(20), nullable=False)  # client1, client2, joint
    category = db.Column(db.String(30), nullable=False)  # retirement, non_retirement, liability
    account_type = db.Column(db.String(50), nullable=False)
    label = db.Column(db.String(100))
    last_four = db.Column(db.String(4))
    interest_rate = db.Column(db.Numeric(6, 3))
    sort_order = db.Column(db.Integer, default=0)

    client = db.relationship("Client", back_populates="accounts")


class Report(db.Model):
    __tablename__ = "reports"
    __table_args__ = (UniqueConstraint("client_id", "year", "quarter", name="uq_client_quarter"),)

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"), nullable=False)
    quarter = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="draft")  # draft, complete

    monthly_inflow = db.Column(db.Numeric(12, 2))
    monthly_outflow = db.Column(db.Numeric(12, 2))

    sacs_pdf_path = db.Column(db.String(500))
    tcc_pdf_path = db.Column(db.String(500))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

    client = db.relationship("Client", back_populates="reports")
    balances = db.relationship("ReportBalance", back_populates="report", cascade="all, delete-orphan")


class ReportBalance(db.Model):
    __tablename__ = "report_balances"
    __table_args__ = (
        UniqueConstraint("report_id", "account_id", "field_key", name="uq_report_balance"),
    )

    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey("reports.id"), nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey("accounts.id"), nullable=True)
    field_key = db.Column(db.String(50), nullable=False, default="")
    amount = db.Column(db.Numeric(14, 2))

    report = db.relationship("Report", back_populates="balances")
    account = db.relationship("Account")
