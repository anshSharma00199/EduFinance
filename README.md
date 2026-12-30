# EduFinance AI

An international education financial intelligence platform helping Indian students planning postgraduate education in the United States understand their complete education expenses, compare education-loan products, calculate repayment obligations, and evaluate financial risks.

## Features

- **Education Cost Calculator** - Calculate complete tuition and living expenses with current or manual inputs
- **Funding Gap Analysis** - Determine how much you need to borrow
- **Loan Comparison** - Compare sample Indian education loan products
- **EMI Calculator** - Calculate monthly repayments with amortization schedules
- **ROI Analysis** - Estimate post-graduation financial outcomes
- **Scenario Simulation** - Test optimistic, expected, and stress financial scenarios
- **PDF Reports** - Generate comprehensive financial assessment reports

## Tech Stack

- **Frontend**: Next.js 15 (App Router), TypeScript, Tailwind CSS, Recharts
- **Backend**: FastAPI, Python 3.12, SQLAlchemy 2.x, PostgreSQL
- **Database**: PostgreSQL 16 with Alembic migrations
- **Financial Engine**: Pure Python Decimal-based deterministic calculations
- **Reports**: ReportLab for PDF generation
- **Infrastructure**: Docker, Docker Compose

## Run locally

Use Python 3.12, Node.js 24, npm and Docker for PostgreSQL 16. These Bash commands assume a fresh checkout and free ports 5432, 8000 and 3000. Run from the project root. The Python lock was generated for Linux and Python 3.12.

```bash
docker compose up -d --wait db
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
export DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/edufinance
python -m alembic upgrade head
python -m alembic check
python scripts/seed_all.py
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal from the project root, run the following.

```bash
cd frontend
npm ci
npm run build
npm start
```

Open http://localhost:3000 and use http://localhost:8000/api/v1/health/db to check the database. For local development use `npm run dev` in place of the production build and start commands. Set `NEXT_PUBLIC_API_URL` including `/api/v1` **before building** if the API runs elsewhere. Set `FRONTEND_URL` on the backend to the exact browser origin. Keep development database credentials on loopback only.

For an existing database, back up first and inspect the migration history. The old startup code could create tables outside Alembic. Do not blindly stamp an existing schema or use a destructive reset.

## Inputs and access

- The catalog has 10 universities and 16 programs. No current verified tuition is bundled. Enter annual USD tuition when a verified effective annual rate is absent. Enter monthly USD living costs when housing estimates have expired. Confirm loan terms with lenders. Historical product rates are examples.
- The cost API takes optional `annual_tuition` and `monthly_living_cost`. Submit fractions for growth and reserve, percentage points for loan and ROI interest, and a decimal fraction for the scenario engine's base interest rate. A loan rate of 10.5 means 10.5 percent. The loan response uses the same unit. Separate moratorium interest is included in totals and paid outside the EMI schedule. Processing fees are excluded.
- Student reports use anonymous possession-based access. POST /api/v1/reports accepts calculated responses with their request inputs. Use the returned access_token as an Authorization Bearer header for GET metadata, GET download and DELETE /api/v1/reports/{id}. Leaving the report screen discards the token. No automatic account creation or token recovery is provided.
- The server recalculates report sections, restricts downloads to one hour, and checks retention hourly while running. PDFs expire after seven days. Associated plan rows expire after thirty days. The DELETE action removes both early. Existing legacy reports without tokens are inaccessible through this API.
- For deployment, configure a private persistent report directory, managed credentials, HTTPS, an exact frontend origin and DEBUG=false. The bundled request limits apply per client address and API worker. Review retention, monitoring, backups and shared rate limits before public launch.

## Checks

With the local API and frontend running, run in new terminals from the project root.

```bash
(cd backend && source .venv/bin/activate && ruff check . && mypy app && python -m pytest -W error)
(cd frontend && npm run lint -- --max-warnings 0 && npm run typecheck && npm test)
(cd frontend && npx playwright install chromium && npm run e2e -- --project=chromium --project="Mobile Chrome")
```

For browser tests use an isolated seeded test database with the sample catalog. The tests create and delete reports. Avoid repeatedly running the suite within a single minute against one API worker due to the report creation limit.

## API Endpoints

All API routes are prefixed with `/api/v1`:

- `GET /health` - Health check
- `GET /universities` - List universities
- `GET /universities/{id}` - University details
- `GET /courses` - Active course catalog
- `GET /courses/{id}` - Course details
- `POST /calculations/education-cost` - Calculate education costs
- `POST /calculations/funding-gap` - Calculate funding gap
- `GET /loans/products` - List loan products
- `GET /loans/products/{id}` - Loan product details
- `POST /calculations/loan` - Calculate EMI and amortization
- `POST /calculations/roi` - Calculate ROI
- `POST /calculations/scenarios` - Run scenario simulations
- `POST /reports` - Generate PDF report
- `GET /reports/{id}` - Get report metadata
- `DELETE /reports/{id}` - Delete the plan and report
- `GET /reports/{id}/download` - Download PDF report

## Financial Calculation Principles

- All monetary calculations use Python `Decimal` (never `float`)
- PostgreSQL `NUMERIC` types for all financial columns
- Deterministic, reproducible calculations
- Explicit FX rate handling (no silent fetching)
- Manual and estimated inputs are disclosed
- Amortization schedules reconcile to zero

## Data Sources

Catalog records and example terms come from backend/scripts. The seed does not include a current tuition feed or live exchange rates. Record your own dated rate and verify prices independently.

## License

MIT License - see LICENSE file for details.