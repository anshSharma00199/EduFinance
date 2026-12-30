# EduFinance AI

An international education financial intelligence platform helping Indian students planning postgraduate education in the United States understand their complete education expenses, compare education-loan products, calculate repayment obligations, and evaluate financial risks.

## Features

- **Education Cost Calculator** - Calculate complete tuition and living expenses with verified data
- **Funding Gap Analysis** - Determine how much you need to borrow
- **Loan Comparison** - Compare verified Indian education loan products
- **EMI Calculator** - Calculate monthly repayments with amortization schedules
- **ROI Analysis** - Estimate post-graduation financial outcomes
- **Scenario Simulation** - Test optimistic, expected, and stress financial scenarios
- **PDF Reports** - Generate comprehensive financial assessment reports

## Tech Stack

- **Frontend**: Next.js 14 (App Router), TypeScript, Tailwind CSS, Recharts
- **Backend**: FastAPI, Python 3.12, SQLAlchemy 2.x, PostgreSQL
- **Database**: PostgreSQL 16 with Alembic migrations
- **Financial Engine**: Pure Python Decimal-based deterministic calculations
- **Reports**: ReportLab for PDF generation
- **Infrastructure**: Docker, Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Make (optional, for convenience commands)

### Development

```bash
# Start all services
make up

# Or manually:
docker compose up --build -d

# Run database migrations
make migrate

# Seed initial data
make seed

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Running Tests

```bash
# All tests
make test

# Backend only
make backend-test

# Frontend only
make frontend-test
```

### Linting & Type Checking

```bash
# All checks
make lint
make typecheck

# Backend only
make backend-lint
make backend-typecheck

# Frontend only
make frontend-lint
make frontend-typecheck
```

## Project Structure

```
edufinance-ai/
├── frontend/                 # Next.js application
│   ├── app/                  # App Router pages
│   ├── components/           # React components
│   ├── lib/                  # Utilities and API client
│   ├── types/                # TypeScript types
│   └── tests/                # Frontend tests
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── core/             # Configuration, database, exceptions
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── repositories/     # Data access layer
│   │   ├── services/         # Business logic
│   │   ├── routers/          # API endpoints
│   │   ├── financial_engine/ # Deterministic calculations
│   │   ├── integrations/     # External APIs
│   │   └── reports/          # PDF generation
│   ├── alembic/              # Database migrations
│   ├── scripts/              # Seed scripts
│   └── tests/                # Backend tests
├── infrastructure/docker/    # Docker configurations
├── docs/                     # Documentation
└── scripts/                  # Utility scripts
```

## API Endpoints

All API routes are prefixed with `/api/v1`:

- `GET /health` - Health check
- `GET /universities` - List universities
- `GET /universities/{id}` - University details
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
- `GET /reports/{id}/download` - Download PDF report

## Financial Calculation Principles

- All monetary calculations use Python `Decimal` (never `float`)
- PostgreSQL `NUMERIC` types for all financial columns
- Deterministic, reproducible calculations
- Explicit FX rate handling (no silent fetching)
- Full provenance tracking for all financial data
- Amortization schedules reconcile to zero

## Data Sources

- University tuition: Official university websites
- Living costs: Verified third-party sources with citations
- Loan products: Official lender documentation
- Exchange rates: Configurable provider with snapshot storage

## License

MIT License - see LICENSE file for details.