> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# API Reference

All endpoints are prefixed with `/api/v1`.

## Base URL
- Development: `http://localhost:8000/api/v1`
- Production: `https://api.edufinance.ai/api/v1`

## Authentication
No authentication required for MVP. All endpoints are public.

## Request/Response Format

### Success Response
```json
{
  "data": {},
  "meta": {}
}
```

### Paginated Response
```json
{
  "items": [],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5
  }
}
```

### Error Response
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message",
    "details": {},
    "request_id": "uuid"
  }
}
```

## Error Codes
| Code | HTTP Status | Description |
|------|-------------|-------------|
| VALIDATION_ERROR | 422 | Request validation failed |
| NOT_FOUND | 404 | Resource not found |
| DATABASE_ERROR | 500 | Database operation failed |
| DATABASE_INTEGRITY_ERROR | 409 | Constraint violation |
| EXTERNAL_API_ERROR | 502 | External service error |
| FINANCIAL_CALCULATION_ERROR | 400 | Calculation error |
| REPORT_GENERATION_ERROR | 500 | PDF generation failed |
| INTERNAL_SERVER_ERROR | 500 | Unexpected error |

---

## Health Endpoints

### GET /health
Basic health check.

**Response**:
```json
{
  "status": "healthy",
  "service": "edufinance-api"
}
```

### GET /health/db
Database connectivity check.

**Response**:
```json
{
  "status": "healthy",
  "database": "connected"
}
```

---

## Universities

### GET /universities
List universities with search, filtering, and pagination.

**Query Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| search | string | - | Search by name or city |
| city | string | - | Filter by city |
| page | integer | 1 | Page number (≥1) |
| page_size | integer | 20 | Items per page (1-100) |

**Response**:
```json
{
  "items": [
    {
      "id": "uuid",
      "name": "string",
      "slug": "string",
      "city": "string",
      "country_id": "uuid",
      "website_url": "string",
      "description": "string|null"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 10,
    "total_pages": 1
  }
}
```

### GET /universities/{university_id}
Get university details with courses.

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| university_id | UUID | University identifier |

**Response**:
```json
{
  "university": {
    "id": "uuid",
    "name": "string",
    "slug": "string",
    "city": "string",
    "country_id": "uuid",
    "website_url": "string",
    "description": "string|null",
    "status": "string",
    "created_at": "datetime",
    "updated_at": "datetime"
  },
  "country": {
    "id": "uuid",
    "name": "string",
    "iso_code": "string",
    "currency_code": "string"
  },
  "courses": [
    {
      "id": "uuid",
      "name": "string",
      "slug": "string",
      "degree_type": "string",
      "field_of_study": "string",
      "duration_months": 24,
      "study_mode": "string",
      "currency_code": "string"
    }
  ]
}
```

---

## Courses

### GET /courses/{course_id}
Get course details with tuition records and sources.

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| course_id | UUID | Course identifier |

**Response**:
```json
{
  "id": "uuid",
  "name": "string",
  "slug": "string",
  "degree_type": "string",
  "field_of_study": "string",
  "duration_months": 24,
  "study_mode": "string",
  "currency_code": "string",
  "status": "string",
  "created_at": "datetime",
  "updated_at": "datetime",
  "tuition_records": [
    {
      "id": "uuid",
      "academic_year": "string",
      "fee_category": "string",
      "amount": "decimal",
      "currency": "string",
      "billing_period": "string",
      "effective_from": "date",
      "effective_until": "date|null",
      "verification_status": "string"
    }
  ],
  "source_records": [
    {
      "id": "uuid",
      "data_source_id": "uuid",
      "entity_type": "string",
      "entity_id": "string",
      "retrieved_at": "datetime",
      "published_at": "datetime|null",
      "verified_at": "datetime|null",
      "valid_from": "date|null",
      "valid_until": "date|null",
      "verification_status": "string",
      "evidence_reference": "string|null"
    }
  ]
}
```

---

## Calculations

### POST /calculations/education-cost
Calculate complete education cost for a course.

**Request Body**:
```json
{
  "course_id": "uuid",
  "duration_months": 24,
  "tuition_growth_rate": "0.050000",
  "living_cost_growth_rate": "0.040000",
  "accommodation_type": "shared",
  "display_currency": "INR",
  "exchange_rate": "83.0000000000",
  "exchange_rate_date": "2024-01-15",
  "include_emergency_reserve": true,
  "emergency_reserve_percent": "0.050000"
}
```

**Field Details**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| course_id | UUID | Yes | Target course |
| duration_months | integer | Yes | Study duration (1-120) |
| tuition_growth_rate | decimal | Yes | Annual tuition growth (0-1) |
| living_cost_growth_rate | decimal | Yes | Annual living cost inflation (0-1) |
| accommodation_type | string | Yes | on_campus, off_campus_shared, off_campus_private, homestay |
| display_currency | string | Yes | ISO 4217 code (INR, USD) |
| exchange_rate | decimal | Yes | 1 USD = X display_currency |
| exchange_rate_date | date | Yes | Rate observation date |
| include_emergency_reserve | boolean | Yes | Include 5% emergency reserve |
| emergency_reserve_percent | decimal | Yes | Reserve percentage (0-1) |

**Response**:
```json
{
  "calculation_id": "uuid",
  "currency": "INR",
  "destination_currency": "USD",
  "total_cost": "6500000.0000",
  "cost_breakdown": [
    {
      "category": "tuition",
      "original_amount": "50000.0000",
      "original_currency": "USD",
      "converted_amount": "4150000.0000",
      "display_currency": "INR",
      "frequency": "annual",
      "study_period": "Year 1",
      "projected_amount": "4150000.0000",
      "exchange_rate": "83.0000000000",
      "exchange_rate_date": "2024-01-15",
      "source_reference": "string|null",
      "is_estimated": false
    }
  ],
  "exchange_rate": {
    "base_currency": "USD",
    "quote_currency": "INR",
    "rate": "83.0000000000",
    "observed_at": "2024-01-15"
  },
  "assumptions": [
    "Base tuition: $50,000.00 USD per annual",
    "Annual growth rate: 5.0000%",
    "Duration: 24 months (2 academic years)",
    "Exchange rate: 1 USD = 83.0000000000 INR (as of 2024-01-15)"
  ],
  "sources": [],
  "warnings": [],
  "calculation_version": "1.0.0"
}
```

### POST /calculations/funding-gap
Calculate funding gap after confirmed funding sources.

**Request Body**:
```json
{
  "total_cost": "6500000.0000",
  "savings": "1000000.0000",
  "family_contribution": "500000.0000",
  "confirmed_scholarship": "200000.0000",
  "currency": "INR"
}
```

**Response**:
```json
{
  "total_cost": "6500000.0000",
  "confirmed_funding": "1700000.0000",
  "funding_gap": "4800000.0000",
  "surplus": "0.0000",
  "currency": "INR"
}
```

### POST /calculations/loan
Calculate EMI and full amortization schedule.

**Request Body**:
```json
{
  "principal": "4000000.0000",
  "annual_interest_rate": "0.100000",
  "tenure_months": 120,
  "currency": "INR",
  "moratorium_months": 12,
  "interest_during_moratorium": "capitalized",
  "disbursement_schedule": [
    {
      "amount": "2000000.0000",
      "date": "2024-08-01"
    },
    {
      "amount": "2000000.0000",
      "date": "2025-01-01"
    }
  ]
}
```

**Response**:
```json
{
  "calculation_id": "uuid",
  "principal": "4000000.0000",
  "annual_interest_rate": "0.100000",
  "tenure_months": 120,
  "monthly_emi": "52860.29",
  "total_interest": "2343234.80",
  "total_repayment": "6343234.80",
  "currency": "INR",
  "amortization_schedule": [
    {
      "period": 1,
      "payment_date": "2026-08-01",
      "opening_balance": "4480000.0000",
      "interest_component": "37333.33",
      "principal_component": "15526.96",
      "emi": "52860.29",
      "closing_balance": "4464473.04"
    }
  ],
  "assumptions": [
    "Principal: ₹44,80,000.00 INR",
    "Annual interest rate: 10.000000%",
    "Tenure: 120 months",
    "Calculation method: Reducing balance"
  ],
  "warnings": [],
  "calculation_version": "1.0.0"
}
```

### POST /calculations/roi
Calculate return on investment analysis.

**Request Body**:
```json
{
  "education_cost": "6500000.0000",
  "loan_amount": "4800000.0000",
  "annual_interest_rate": "0.100000",
  "tenure_months": 120,
  "estimated_take_home_monthly_income": "150000.0000",
  "monthly_living_expenses": "50000.0000",
  "employment_delay_months": 3,
  "currency": "INR"
}
```

**Response**:
```json
{
  "calculation_id": "uuid",
  "monthly_emi": "63432.35",
  "estimated_monthly_surplus": "36567.65",
  "total_repayment": "7611882.00",
  "total_interest": "2811882.00",
  "cash_flow_projection": [
    {
      "period": 1,
      "period_label": "Study Month 1",
      "income": "0.00",
      "living_expenses": "0.00",
      "loan_emi": "0.00",
      "net_cash_flow": "0.00",
      "cumulative_cash_flow": "0.00"
    }
  ],
  "break_even_month": 18,
  "assumptions": [],
  "warnings": [],
  "calculation_version": "1.0.0"
}
```

### POST /calculations/scenarios
Run optimistic, expected, and stress scenario simulations.

**Request Body**:
```json
{
  "base_inputs": {
    "base_tuition": "50000",
    "duration_months": 24,
    "tuition_growth_rate": "0.050000",
    "living_cost_growth_rate": "0.040000",
    "monthly_living_cost": "1500",
    "accommodation_type": "shared",
    "display_currency": "INR",
    "exchange_rate": "83.0000000000",
    "exchange_rate_date": "2024-01-15",
    "include_emergency_reserve": true,
    "emergency_reserve_percent": "0.050000",
    "insurance_annual": "1000",
    "travel_one_time": "100000",
    "visa_fees_one_time": "15000",
    "books_supplies_annual": "500",
    "one_time_fees": "0",
    "savings": "1000000.0000",
    "family_contribution": "500000.0000",
    "confirmed_scholarships": "200000.0000",
    "annual_interest_rate": "0.100000",
    "tenure_months": 120,
    "estimated_take_home_monthly_income": "150000.0000",
    "monthly_living_expenses": "50000.0000",
    "employment_delay_months": 3
  },
  "scenario_adjustments": {
    "optimistic": {
      "tuition_growth_adjustment": "-0.02",
      "living_cost_adjustment": "-0.01",
      "salary_adjustment": "0.15",
      "employment_delay_months": -3,
      "fx_rate_adjustment": "-0.05",
      "interest_rate_adjustment": "-0.01"
    },
    "expected": {
      "tuition_growth_adjustment": "0",
      "living_cost_adjustment": "0",
      "salary_adjustment": "0",
      "employment_delay_months": 0,
      "fx_rate_adjustment": "0",
      "interest_rate_adjustment": "0"
    },
    "stress": {
      "tuition_growth_adjustment": "0.05",
      "living_cost_adjustment": "0.04",
      "salary_adjustment": "-0.20",
      "employment_delay_months": 6,
      "fx_rate_adjustment": "0.10",
      "interest_rate_adjustment": "0.02"
    }
  }
}
```

**Response**:
```json
{
  "calculation_id": "uuid",
  "scenarios": {
    "optimistic": {
      "scenario_name": "optimistic",
      "total_cost": "5800000.0000",
      "funding_gap": "4100000.0000",
      "monthly_emi": "54000.00",
      "total_repayment": "6480000.00",
      "monthly_surplus": "50000.00",
      "break_even_month": 12,
      "assumptions": [],
      "warnings": []
    },
    "expected": { ... },
    "stress": { ... }
  },
  "comparison": {
    "cost_range": { "min": "5800000.0000", "max": "7800000.0000" },
    "emi_range": { "min": "54000.00", "max": "72000.00" },
    "surplus_range": { "min": "20000.00", "max": "50000.00" }
  },
  "calculation_version": "1.0.0"
}
```

---

## Loans

### GET /loans/products
List active loan products with optional filtering.

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| amount | integer | Filter by loan amount |
| currency | string | Filter by currency |
| page | integer | Page number (default 1) |
| page_size | integer | Items per page (default 20) |

**Response**:
```json
{
  "items": [
    {
      "id": "uuid",
      "lender_id": "uuid",
      "product_name": "string",
      "currency": "string",
      "min_loan_amount": "decimal",
      "max_loan_amount": "decimal",
      "status": "string",
      "lender": {
        "id": "uuid",
        "name": "string",
        "country": "string",
        "website_url": "string"
      },
      "latest_term": {
        "id": "uuid",
        "interest_rate_min": "0.0915",
        "interest_rate_max": "0.1115",
        "interest_type": "floating",
        "fixed_or_floating": "floating",
        "processing_fee": "10000.0000",
        "collateral_requirement": "Required above 7.5L",
        "moratorium_months": 12,
        "repayment_tenure_months": 180,
        "interest_accrual_method": "simple",
        "capitalization_method": "at_moratorium_end",
        "effective_from": "2024-01-01",
        "effective_until": null,
        "verification_status": "verified"
      }
    }
  ],
  "pagination": { ... }
}
```

### GET /loans/products/{product_id}
Get detailed loan product information.

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| product_id | UUID | Loan product identifier |

**Response**:
```json
{
  "id": "uuid",
  "lender_id": "uuid",
  "product_name": "string",
  "currency": "string",
  "min_loan_amount": "decimal",
  "max_loan_amount": "decimal",
  "status": "string",
  "created_at": "datetime",
  "updated_at": "datetime",
  "lender": {
    "id": "uuid",
    "name": "string",
    "country": "string",
    "website_url": "string"
  },
  "latest_term": {
    "id": "uuid",
    "interest_rate_min": "0.0915",
    "interest_rate_max": "0.1115",
    "interest_type": "floating",
    "fixed_or_floating": "floating",
    "processing_fee": "10000.0000",
    "collateral_requirement": "Required above 7.5L",
    "moratorium_months": 12,
    "repayment_tenure_months": 180,
    "interest_accrual_method": "simple",
    "capitalization_method": "at_moratorium_end",
    "effective_from": "2024-01-01",
    "effective_until": null,
    "verification_status": "verified"
  }
}
```

---

## Reports

### POST /reports
Generate PDF financial report.

**Request Body**:
```json
{
  "cost_calculation": {},
  "funding_gap": {},
  "loan_calculation": {},
  "roi_calculation": {},
  "scenario_simulation": {},
  "selected_loan_product_id": "uuid|null",
  "manual_loan_assumptions": {}
}
```

**Response**:
```json
{
  "report_id": "uuid",
  "status": "completed",
  "download_url": "/api/v1/reports/{report_id}/download",
  "created_at": "datetime"
}
```

### GET /reports/{report_id}
Get report metadata.

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| report_id | UUID | Report identifier |

**Response**:
```json
{
  "report_id": "uuid",
  "status": "completed",
  "download_url": "/api/v1/reports/{report_id}/download",
  "created_at": "datetime"
}
```

### GET /reports/{report_id}/download
Download PDF report file.

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| report_id | UUID | Report identifier |

**Response**: PDF file (application/pdf)

---

## Rate Limits

| Endpoint | Limit |
|----------|-------|
| Calculations | 30 req/min |
| Reports | 5 req/min |
| University/Course/Loan listing | 60 req/min |

## Decimal Serialization

All monetary values are serialized as strings to preserve precision:
- `"1000000.0000"` not `1000000.0`
- Interest rates: `"0.100000"` not `0.1`
- Exchange rates: `"83.0000000000"` not `83.0`

Clients must parse these as Decimal/BigDecimal types, not float.