# AW Client Report Portal

A portal for EF Financial Planning where the team enters client financial data and generates quarterly **SACS** (cashflow) and **TCC** (net worth) PDF reports in minutes instead of a full day of manual work.

Built as a job assessment deliverable: local runnable code repo with demo data.

## Problem

The team (~3 people, ~6 clients) currently spends a full day per client meeting pulling balances from Pinnacle Bank, Schwab, Zillow, and other sources, then manually calculating totals in Canva/Word — often with errors. This portal centralizes client profiles, automates all math, and generates fixed-layout PDFs.

## Quick Start

### Prerequisites

- Python 3.11+
- No system libraries required (PDFs generated with ReportLab)

### Setup

On macOS, use `python3` / `pip3` (there is often no `python` command until the venv is active):

```bash
cd ai_automation_assessment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py
python run.py
```

Or run the helper script:

```bash
./setup.sh
source .venv/bin/activate
python run.py
```

Open **http://127.0.0.1:5001** (default port; macOS often blocks 5000 for AirPlay)

If port 5001 is busy: `PORT=8080 python run.py`

### Demo Walkthrough

1. Home page shows **Sample Family** (seeded).
2. Click **View** → see profile, accounts, and Q1 2026 complete report.
3. Click **Download SACS** or **Download TCC** to get PDFs.
4. To try the full flow:
   - **+ New Client** or edit Sample Family
   - **Generate Report** for a new quarter
   - Enter balances (use **Use last** buttons where shown)
   - Watch **Live Totals** update in the sidebar
   - **Complete Report** → download PDFs

## Calculation Rules

All math is deterministic (no AI).

**SACS**
- Excess = Inflow − Outflow
- Private Reserve Target = (6 × monthly outflow) + sum(insurance deductibles)

**TCC**
- Client 1 Retirement Total = sum of Client 1 retirement balances
- Client 2 Retirement Total = sum of Client 2 retirement balances
- Non-Retirement Total = sum of non-retirement balances (**trust excluded**)
- Grand Total Net Worth = C1 Retirement + C2 Retirement + Non-Retirement + Trust
- Liabilities Total = sum of liabilities (**displayed separately, NOT subtracted from net worth**)

## Tech Stack

| Layer | Choice |
|-------|--------|
| Frontend | HTML, CSS, vanilla JS |
| Backend | Python / Flask |
| Database | SQLite |
| PDF | ReportLab (fixed-layout, portable — no system deps) |

## Project Structure

```
app/
  models.py           # Client, Account, Report, ReportBalance
  routes/             # clients, reports, exports
  services/
    calculations.py   # PRD-exact formulas
    report_data.py    # balance helpers
    pdf_sacs.py       # SACS PDF
    pdf_tcc.py        # TCC PDF
  templates/          # UI + PDF HTML templates
  static/             # CSS, JS
tests/
  test_calculations.py
seed.py
run.py
```

## Running Tests

```bash
pytest tests/ -v
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `FLASK_SECRET_KEY` | Flask session secret |
| `DATABASE_PATH` | SQLite file path (default: `./data/portal.db`) |
| `APP_PASSWORD` | Optional HTTP basic auth (user: `admin`) |

## Known Limitations (V1)

- **PDF layouts are approximate** — built from PRD descriptions without customer sample PDFs. PDF drawing code lives in `app/services/pdf_sacs.py` and `pdf_tcc.py` for easy tuning when samples arrive.
- **Canva export** not implemented (PDF download is primary output).
- **No external API integrations** — all data entered manually (intentional per PRD).
- **No authentication by default** — set `APP_PASSWORD` for basic protection.

## Future (V2 per PRD)

- RightCapital / Schwab / Zillow API integrations
- Canva API export
- Dropbox auto-save
- Railway deployment with volume for SQLite

## License

Assessment project — internal use.
