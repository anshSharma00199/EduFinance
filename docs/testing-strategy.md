> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# Testing Strategy

## Overview

Multi-layered testing approach covering unit, integration, and end-to-end tests for both frontend and backend.

## Testing Pyramid

```
                    ┌─────────────┐
                    │   E2E       │  ← Few, critical user journeys
                    │  (Playwright)│
                 ┌───────────────┐
                 │  Integration  │  ← API contracts, DB operations
                 │   (pytest)    │
              ┌─────────────────────┐
              │      Unit           │  ← Many, fast, isolated
              │  (pytest + vitest)  │
              └─────────────────────┘
```

---

## Backend Testing (Python/pytest)

### Unit Tests
**Location**: `backend/app/financial_engine/tests/`, `backend/tests/`

**Coverage Targets**:
- Financial engine: 100% (critical calculations)
- Services: 90%
- Models: 80%
- Utilities: 90%

**Run Command**:
```bash
cd backend
python -m pytest app/financial_engine/tests -v
python -m pytest tests/ -v
```

### Financial Engine Tests (Critical)

#### Money Utilities (`test_money.py`)
- Decimal conversion and validation
- Safe arithmetic operations
- Quantization and rounding
- Percentage conversions
- Error handling for invalid inputs

#### Currency (`test_currency.py`)
- Exchange rate validation
- Currency conversion (base→quote, quote→base)
- Same-currency passthrough
- Invalid currency pair handling

#### Tuition Projection (`test_tuition.py`)
- Annual, semester, quarterly billing
- Growth rate application
- Zero growth edge case
- Single year vs multi-year
- Input validation (negative, zero)

#### Cost Calculator (`test_cost_calculator.py`)
- Basic cost calculation with all components
- Emergency reserve inclusion/exclusion
- Insurance, travel, visa, books add-ons
- Currency conversion integration
- Assumptions and warnings generation

#### Funding Gap (`test_funding_gap.py`)
- Positive gap (loan needed)
- Zero gap (exact funding)
- Surplus (funding exceeds cost)
- Negative input validation
- Breakdown accuracy

#### Interest (`test_interest.py`)
- Simple interest (various day counts)
- Monthly compounding
- Moratorium interest with different capitalization methods
- Edge cases (zero days, zero rate)

#### EMI (`test_emi.py`)
- Standard EMI calculation
- Zero interest edge case
- Various tenures and rates
- Known value verification
- Input validation

#### Amortization (`test_amortization.py`)
- Schedule generation
- Reconciliation (principal sum = original)
- Interest decreasing, principal increasing
- Final balance zero
- Zero interest schedule
- Validation function

#### ROI (`test_roi.py`)
- Positive/negative surplus
- Break-even calculation
- Cash flow phases (study, job search, employment)
- Income growth and expense inflation
- Zero income warning

#### Scenarios (`test_scenarios.py`)
- Three scenario execution
- Optimistic < Expected < Stress ordering
- Comparison ranges
- Full recalculation per scenario

### Integration Tests
**Location**: `backend/tests/integration/`

**Coverage**:
- API endpoint contracts
- Database operations (CRUD)
- Request validation
- Error handling
- Decimal serialization
- Authentication (when added)

**Test Database**: SQLite in-memory for speed, PostgreSQL for CI

**Run Command**:
```bash
cd backend
python -m pytest tests/integration -v
```

### Test Configuration
**File**: `backend/tests/conftest.py`
- Async test session fixture
- In-memory SQLite test database
- Test settings override
- Transaction rollback per test

---

## Frontend Testing (TypeScript/Vitest + Playwright)

### Unit Tests
**Location**: `frontend/tests/`

**Run Command**:
```bash
cd frontend
npm run test
npm run test:watch
npm run test:ui
```

**Coverage Targets**:
- Utility functions: 100%
- Formatters: 100%
- Custom hooks: 90%
- Components: 80%

### Component Tests
**Key Components**:
- `LoadingState`, `ErrorState`, `EmptyState`
- `CurrencyDisplay`, `CurrencyInput`
- `SourceDisclosure`, `VerificationBadge`
- `Button`, `Input`, `Select`, `Card`
- Form validation with Zod schemas

### E2E Tests (Playwright)
**Location**: `frontend/tests/e2e/`

**Run Command**:
```bash
cd frontend
npx playwright test
npx playwright test --ui
```

**Critical User Journeys**:
1. **Landing → Calculator → Result**
   - Load landing page
   - Navigate to cost calculator
   - Select course
   - Fill form
   - Submit
   - Verify result displays

2. **University Search → Course Selection**
   - Load universities page
   - Search/filter
   - Click university
   - View courses

3. **Full Planner Workflow**
   - Start planner
   - Select university & course
   - Enter costs
   - Enter funding
   - Compare loans
   - Calculate repayment
   - ROI analysis
   - Run scenarios
   - Generate report
   - Download PDF

4. **Loan Comparison**
   - Load loans page
   - Filter by amount
   - View product details
   - Calculate EMI

5. **Error Handling**
   - Invalid form submission
   - Network error recovery
   - 404 pages

### Test Data
- Mock API responses via MSW (Mock Service Worker)
- Seeded test database for integration tests
- Fixed test data for deterministic assertions

---

## Financial Calculation Testing Principles

### Golden Test Cases
Each financial function has independently calculated expected values:

```python
# Example: EMI test with known values
def test_emi_known_values():
    # 10L at 10% for 10 years = 13,215.07
    result = calculate_emi(
        principal=Decimal("1000000"),
        annual_interest_rate=Decimal("0.10"),
        tenure_months=120,
        currency="INR"
    )
    assert result.emi == Decimal("13215.07")
```

### Property-Based Testing
For critical functions, property-based tests verify invariants:

```python
# Amortization invariants
def test_amortization_properties():
    schedule = generate_amortization_schedule(...)
    
    # Total principal repaid equals original
    assert sum(e.principal_component for e in schedule) == principal
    
    # Interest strictly decreasing (for positive rate)
    if rate > 0:
        for i in range(len(schedule)-1):
            assert schedule[i].interest >= schedule[i+1].interest
    
    # Principal strictly increasing (for positive rate)
    if rate > 0:
        for i in range(len(schedule)-1):
            assert schedule[i].principal <= schedule[i+1].principal
    
    # Final balance zero
    assert schedule[-1].closing_balance == Decimal("0")
```

### Edge Case Coverage
| Scenario | Tested |
|----------|--------|
| Zero interest rate | ✓ |
| Zero growth rate | ✓ |
| Single period | ✓ |
| Maximum tenure (360 months) | ✓ |
| Very large amounts (10Cr) | ✓ |
| Negative inputs (rejected) | ✓ |
| NaN/Infinity (rejected) | ✓ |
| Float inputs (rejected) | ✓ |

---

## Continuous Integration

### GitHub Actions Workflow (Planned)
```yaml
# .github/workflows/test.yml
on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: cd backend && pip install -r requirements.txt
      - run: cd backend && alembic upgrade head
      - run: cd backend && python scripts/seed_all.py
      - run: cd backend && python -m pytest -v

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20' }
      - run: cd frontend && npm ci
      - run: cd frontend && npm run test
      - run: cd frontend && npm run lint
      - run: cd frontend && npx tsc --noEmit

  e2e-tests:
    runs-on: ubuntu-latest
    needs: [backend-tests, frontend-tests]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20' }
      - run: docker compose up -d
      - run: sleep 30
      - run: cd frontend && npx playwright install --with-deps
      - run: cd frontend && npx playwright test
```

---

## Code Quality Gates

### Pre-commit Hooks (Recommended)
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.7.0
    hooks:
      - id: mypy
        args: [--strict]

  - repo: local
    hooks:
      - id: frontend-lint
        name: Frontend Lint
        entry: cd frontend && npm run lint
        language: system
        types: [file]
        files: \.(ts|tsx)$
```

### Required Checks Before Merge
- [ ] All backend tests pass
- [ ] All frontend tests pass
- [ ] E2E tests pass
- [ ] Backend linting clean (`ruff check .`)
- [ ] Frontend linting clean (`npm run lint`)
- [ ] Type checking clean (`mypy app`, `npx tsc --noEmit`)
- [ ] Backend build succeeds
- [ ] Frontend build succeeds (`npm run build`)
- [ ] No console errors in E2E runs

---

## Performance Testing

### Backend Benchmarks
Target latencies (p95):
- University listing: < 100ms
- Course detail: < 100ms
- Education cost calculation: < 500ms
- EMI calculation: < 100ms
- Full scenario simulation: < 1000ms
- PDF generation: < 3000ms

### Frontend Performance
Core Web Vitals targets (Lighthouse):
- LCP: < 2.5s
- INP: < 200ms
- CLS: < 0.1

### Load Testing (Future)
- k6 scripts for API endpoints
- 100 concurrent users target
- 99th percentile < 2s for calculations

---

## Test Data Management

### Seed Data for Tests
- Minimal deterministic seed for integration tests
- Separate from development seed
- Includes edge cases (zero growth, max tenure, etc.)

### Database Isolation
- Each test runs in transaction
- Automatic rollback after test
- No shared state between tests

### Mock Strategies
- External APIs: MSW handlers
- Database: SQLite in-memory
- Time: Fixed clock for deterministic tests
- Random: Seeded RNG for reproducible data

---

## Debugging Failed Tests

### Common Issues
1. **Decimal precision**: Use string constructors, not float
2. **Async DB**: Ensure proper await on all operations
3. **Date handling**: Use UTC consistently
4. **Float contamination**: Never mix float and Decimal

### Debugging Commands
```bash
# Run single test with output
pytest tests/integration/test_calculations_api.py::TestCostCalculationAPI::test_education_cost_calculation -v -s

# Run with pdb on failure
pytest tests/... -x --pdb

# Frontend test with browser
npm run test:ui

# Playwright headed mode
npx playwright test --headed
```

---

## Metrics & Reporting

### Coverage Reports
```bash
# Backend
cd backend && python -m pytest --cov=app --cov-report=html

# Frontend
cd frontend && npm run test -- --coverage
```

### Test Reports
- JUnit XML for CI integration
- HTML coverage reports
- Playwright HTML reports with traces

### Quality Metrics Tracking
- Test execution time trends
- Flaky test detection
- Coverage regression alerts
- Performance regression alerts