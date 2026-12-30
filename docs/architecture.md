> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# Architecture Overview

## System Architecture

EduFinance AI follows a modular monolith architecture with clear separation of concerns:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Frontend      │────▶│   Backend       │────▶│   Database      │
│   (Next.js)     │     │   (FastAPI)     │     │   (PostgreSQL)  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                              │
                              ▼
                      ┌─────────────────┐
                      │ Financial Engine│
                      │ (Pure Python)   │
                      └─────────────────┘
```

## Frontend Architecture

### Technology Stack
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript (strict mode)
- **Styling**: Tailwind CSS
- **Forms**: React Hook Form + Zod validation
- **Charts**: Recharts
- **State**: Server Components by default, Client Components for interactivity
- **API Client**: Typed fetch-based client with Decimal string serialization

### Page Structure
```
app/
├── (marketing)/          # Public pages
│   ├── page.tsx          # Landing page
│   ├── universities/     # University directory
│   ├── calculators/      # Standalone calculators
│   ├── loans/            # Loan comparison
│   └── guides/           # Educational guides
├── planner/              # Multi-step financial planner (private)
│   ├── page.tsx          # Main planner with stepper
│   ├── costs/            # Step 2: Education costs
│   ├── funding/          # Step 3: Funding analysis
│   ├── loans/            # Step 4: Loan comparison
│   ├── repayment/        # Step 5: Repayment schedule
│   ├── roi/              # Step 6: ROI analysis
│   ├── scenarios/        # Step 7: Scenario simulation
│   └── report/           # Step 8: Final report
└── api/                  # API routes (if needed)
```

### Component Organization
```
components/
├── layout/               # Layout components (Navbar, Footer, PageContainer)
├── university/           # University-specific components
├── calculator/           # Calculator form components
├── loans/                # Loan comparison components
├── charts/               # Recharts wrapper components
├── reports/              # Report preview/download components
├── common/               # Shared components (Loading, Error, Empty states)
└── ui/                   # Base UI components (Button, Input, Select, Card)
```

## Backend Architecture

### Technology Stack
- **Framework**: FastAPI
- **Language**: Python 3.12
- **ORM**: SQLAlchemy 2.x (async)
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Financial Math**: Pure Python Decimal
- **PDF Generation**: ReportLab

### Module Structure
```
app/
├── core/                 # Core infrastructure
│   ├── config.py         # Pydantic Settings configuration
│   ├── database.py       # Async database engine and session
│   ├── exceptions.py     # Custom exception hierarchy
│   ├── error_handlers.py # Global exception handlers
│   ├── logging.py        # Structured JSON logging
│   └── constants.py      # Application constants
├── models/               # SQLAlchemy models
├── schemas/              # Pydantic request/response schemas
├── repositories/         # Data access layer
├── services/             # Business logic layer
├── routers/              # API route handlers
├── financial_engine/     # Deterministic financial calculations
│   ├── money.py          # Decimal utilities
│   ├── currency.py       # Currency conversion
│   ├── cost_models.py    # Cost projection models
│   ├── tuition.py        # Tuition projection
│   ├── cost_calculator.py# Education cost calculation
│   ├── funding_gap.py    # Funding gap calculation
│   ├── loan_models.py    # Loan data models
│   ├── disbursement.py   # Disbursement scheduling
│   ├── interest.py       # Interest accrual
│   ├── emi.py            # EMI calculation
│   ├── amortization.py   # Amortization schedules
│   ├── roi.py            # ROI analysis
│   ├── scenarios.py      # Scenario simulation
│   ├── risk.py           # Risk assessment
│   └── exceptions.py     # Financial engine exceptions
├── integrations/         # External API integrations
└── reports/              # PDF report generation
```

## Financial Engine Design Principles

### 1. Deterministic Calculations
- All monetary operations use Python `Decimal` (never `float`)
- No hidden assumptions or magic numbers
- Every calculation is reproducible given the same inputs

### 2. Explicit Assumptions
- All growth rates, exchange rates, and parameters are explicit inputs
- No silent fetching of external data during calculations
- Assumptions are documented in every result

### 3. Precision Handling
- Monetary amounts: `NUMERIC(19,4)` in DB, 4 decimal places in Python
- Exchange rates: `NUMERIC(20,10)` in DB, 10 decimal places in Python
- Interest rates: `NUMERIC(9,6)` in DB, 6 decimal places in Python
- Rounding: `ROUND_HALF_UP` for display, full precision internally

### 4. Calculation Flow
```
Input Validation → Cost Projection → Currency Conversion → 
Funding Gap → Loan Terms → Moratorium Interest → 
EMI Calculation → Amortization → ROI → Scenarios → Report
```

## Database Design

### Core Entities
- **Country** - Destination countries (USA only for MVP)
- **University** - Universities with location and metadata
- **Course** - Graduate programs with duration and field
- **TuitionRecord** - Historical tuition with source provenance
- **LivingCostRecord** - City-level living expenses by category
- **Lender** - Indian banks and financial institutions
- **LoanProduct** - Education loan products
- **LoanTermVersion** - Versioned loan terms with effective dates
- **DataSource** - Source metadata (official, third-party, estimated)
- **SourceRecord** - Links data to specific sources with verification status
- **ExchangeRateSnapshot** - Historical FX rates with provider/timestamp
- **FinancialPlan** - Anonymous user financial plans
- **FinancialScenario** - Scenario simulation results
- **Report** - Generated PDF reports

### Key Constraints
- All monetary columns use `NUMERIC` with appropriate precision
- Check constraints for positive amounts, valid date ranges
- Unique constraints on slugs, ISO codes
- Foreign keys with cascade delete where appropriate
- Indexes on frequently queried columns (slugs, dates, verification status)

## API Design

### Versioning
All endpoints prefixed with `/api/v1`

### Response Format
```json
{
  "data": {},
  "pagination": {},
  "meta": {}
}
```

### Error Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": {},
    "request_id": "uuid"
  }
}
```

### Key Endpoints
- `GET /universities` - List/search universities
- `GET /universities/{id}` - University detail with courses
- `GET /courses/{id}` - Course detail with tuition records
- `POST /calculations/education-cost` - Calculate total education cost
- `POST /calculations/funding-gap` - Calculate funding gap
- `GET /loans/products` - List loan products
- `POST /calculations/loan` - Calculate EMI and amortization
- `POST /calculations/roi` - Calculate ROI
- `POST /calculations/scenarios` - Run scenario simulation
- `POST /reports` - Generate PDF report

## Security Considerations

### Data Protection
- No authentication in MVP (anonymous usage)
- No PII stored
- Financial plans identified by secure random tokens
- Report storage with access control

### API Security
- CORS restricted to frontend origin
- Request validation with Pydantic
- Rate limiting on calculation endpoints
- No sensitive data in error responses

### Financial Integrity
- Decimal arithmetic prevents floating-point errors
- Immutable loan terms with versioning
- Full audit trail via source records
- Calculation versioning for reproducibility

## Deployment Architecture

### Development
- Docker Compose with 3 services (PostgreSQL, FastAPI, Next.js)
- Hot reload for both frontend and backend
- Shared volumes for development

### Production
- **Frontend**: Vercel (static + SSR)
- **Backend**: Render/Railway (containerized FastAPI)
- **Database**: Managed PostgreSQL (RDS/Cloud SQL)
- **Storage**: S3-compatible for PDF reports
- **Monitoring**: Structured JSON logs + health endpoints

## Scalability Considerations

### Current MVP Limits
- No Redis caching (acceptable for low traffic)
- No background workers (all calculations synchronous)
- Single database instance
- File-based report storage

### Future Enhancements
- Redis for caching university/loan data
- Celery for async report generation
- Read replicas for database scaling
- CDN for static assets
- Rate limiting with Redis