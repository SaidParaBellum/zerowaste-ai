# ZeroWaste AI
Food waste prevention prototype for Arbiter Hacks V1 — Rethinking Waste.

## Run locally
Python 3.11+ and Node.js 20+ recommended.

Terminal 1:
```sh
cd backend
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py runserver
```
Terminal 2:
```sh
cd frontend
npm install
npm run dev
```
Open http://localhost:3000, select Inventory, import sample.csv from the repository root. Use one row per expiry batch. History is chronological daily unit sales separated by semicolons. Default database is SQLite; PostgreSQL is optional via POSTGRES_HOST, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD. Set NEXT_PUBLIC_API_URL to the deployed backend API base and CORS_ORIGINS to the frontend origin if deploying.

## Method
Random forest with weekday index and trailing seven-day mean; short histories use the mean. Forecasts are recursive. Projected waste is max(0, stock minus predicted sales before expiry). Risk share is projected unsold fraction, not a calibrated probability. Intervention simulator assumes a user-selected demand uplift; it does not predict causal discount effects. Saved cost is inventory cost, not net profit. The sample is synthetic. No real waste reduction has been established. Assistant is a rule-based briefing, not an LLM.

## Theme statement
Retail food expires before sale. ZeroWaste AI prioritizes batches for early intervention using inventory, expiry and sales history. We would measure actual discarded kilograms per week against comparable baseline stores or periods, alongside forecast MAE, revenue and intervention costs. The current simulator is a scenario, not a field trial.

## Next steps
Authentication, tenant isolation, migrations, inventory batch reconciliation, real historical data, time-based backtesting and calibrated uncertainty, measured intervention effectiveness, donation workflows. Do not expose this unauthenticated demo to sensitive business data.

## Demo script (2–3 minutes)
Show the waste problem, import the sample CSV, explain the forecast and risk share, adjust the intervention slider, show recommendations, explain limitations and next steps. Record actual working software and upload to YouTube or Vimeo. Publish repository and submit links before deadline.
