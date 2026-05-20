from pathlib import Path

from flask import Blueprint, current_app, redirect, send_file, url_for

from app.models import Report
from app.services.pdf_sacs import generate_sacs_pdf
from app.services.pdf_tcc import generate_tcc_pdf
from app.services.report_data import get_report_totals

bp = Blueprint("exports", __name__)


def _pdf_dir(report_id: int) -> Path:
    base = Path(current_app.config.get("PDF_OUTPUT_DIR", "data/reports"))
    path = base / str(report_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


@bp.route("/reports/<int:report_id>/pdf/sacs")
def download_sacs(report_id):
    report = Report.query.get_or_404(report_id)
    if report.status != "complete":
        return redirect(url_for("reports.edit_report", report_id=report_id))

    totals = get_report_totals(report)
    out_dir = _pdf_dir(report_id)
    pdf_path = out_dir / f"sacs_Q{report.quarter}_{report.year}.pdf"

    if not pdf_path.exists():
        generate_sacs_pdf(report, totals, pdf_path)

    report.sacs_pdf_path = str(pdf_path)
    from app.models import db

    db.session.commit()

    return send_file(pdf_path, as_attachment=True, download_name=pdf_path.name)


@bp.route("/reports/<int:report_id>/pdf/tcc")
def download_tcc(report_id):
    report = Report.query.get_or_404(report_id)
    if report.status != "complete":
        return redirect(url_for("reports.edit_report", report_id=report_id))

    totals = get_report_totals(report)
    out_dir = _pdf_dir(report_id)
    pdf_path = out_dir / f"tcc_Q{report.quarter}_{report.year}.pdf"

    if not pdf_path.exists():
        generate_tcc_pdf(report, totals, pdf_path)

    report.tcc_pdf_path = str(pdf_path)
    from app.models import db

    db.session.commit()

    return send_file(pdf_path, as_attachment=True, download_name=pdf_path.name)
