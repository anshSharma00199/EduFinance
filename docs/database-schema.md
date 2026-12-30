> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# Database Schema Documentation

## Overview

PostgreSQL 16 database with SQLAlchemy 2.x ORM and Alembic migrations.

All monetary columns use `NUMERIC` types with specific precision:
- **Monetary amounts**: `NUMERIC(19,4)` - 15 digits integer, 4 decimal places
- **Exchange rates**: `NUMERIC(20,10)` - 10 digits integer, 10 decimal places
- **Interest rates**: `NUMERIC(9,6)` - 3 digits integer, 6 decimal places (stored as decimal, e.g., 0.10 for 10%)
- **Percentages**: `NUMERIC(9,6)`

## Tables

### countries
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| name | VARCHAR(100) | NOT NULL, UNIQUE | Country name |
| iso_code | VARCHAR(3) | NOT NULL, UNIQUE | ISO 3166-1 alpha-3 code |
| currency_code | VARCHAR(3) | NOT NULL | ISO 4217 currency code |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, default now() | Last update timestamp |

**Indexes**: `ix_countries_iso_code`, `ix_countries_name`

---

### universities
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| country_id | UUID | FK → countries.id, NOT NULL | Reference to country |
| name | VARCHAR(200) | NOT NULL | University name |
| slug | VARCHAR(250) | NOT NULL, UNIQUE | URL-friendly identifier |
| city | VARCHAR(100) | NOT NULL | City location |
| website_url | VARCHAR(500) | NOT NULL | Official website |
| description | VARCHAR(2000) | NULLABLE | Description |
| status | VARCHAR(20) | NOT NULL, default 'active' | Status (active/inactive) |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, default now() | Last update timestamp |

**Indexes**: `ix_universities_country_id`, `ix_universities_slug`, `ix_universities_name`

**Foreign Keys**: `country_id` → `countries.id` (CASCADE DELETE)

---

### courses
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| university_id | UUID | FK → universities.id, NOT NULL | Reference to university |
| name | VARCHAR(200) | NOT NULL | Course name |
| slug | VARCHAR(250) | NOT NULL | URL-friendly identifier |
| degree_type | VARCHAR(100) | NOT NULL | Degree type (MS, MEng, MBA, etc.) |
| field_of_study | VARCHAR(100) | NOT NULL | Field of study |
| duration_months | INTEGER | NOT NULL | Program duration in months |
| study_mode | VARCHAR(50) | NOT NULL, default 'full_time' | Study mode |
| currency_code | VARCHAR(3) | NOT NULL, default 'USD' | Tuition currency |
| status | VARCHAR(20) | NOT NULL, default 'active' | Status |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, default now() | Last update timestamp |

**Indexes**: `ix_courses_university_id`, `ix_courses_slug`, `ix_courses_name`, `ix_courses_field_of_study`

**Foreign Keys**: `university_id` → `universities.id` (CASCADE DELETE)

---

### tuition_records
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| course_id | UUID | FK → courses.id, NOT NULL | Reference to course |
| academic_year | VARCHAR(20) | NOT NULL | Academic year (e.g., "2024-25") |
| fee_category | VARCHAR(50) | NOT NULL | Fee category (tuition, fees, etc.) |
| amount | NUMERIC(19,4) | NOT NULL | Fee amount |
| currency | VARCHAR(3) | NOT NULL | Currency code |
| billing_period | VARCHAR(20) | NOT NULL | Billing period (annual, semester, etc.) |
| effective_from | DATE | NOT NULL | Effective from date |
| effective_until | DATE | NULLABLE | Effective until date |
| source_record_id | UUID | FK → source_records.id, NULLABLE | Source reference |
| verification_status | VARCHAR(20) | NOT NULL, default 'unverified' | Verification status |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |

**Indexes**: `ix_tuition_records_course_id`, `ix_tuition_records_academic_year`, `ix_tuition_records_verification_status`, `ix_tuition_records_effective_dates`

**Check Constraints**:
- `ck_tuition_amount_positive`: `amount > 0`
- `ck_tuition_date_range`: `effective_until IS NULL OR effective_until >= effective_from`

**Foreign Keys**: 
- `course_id` → `courses.id` (CASCADE DELETE)
- `source_record_id` → `source_records.id` (SET NULL)

---

### living_cost_records
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| country_id | UUID | FK → countries.id, NOT NULL | Reference to country |
| city | VARCHAR(100) | NOT NULL | City name |
| expense_category | VARCHAR(50) | NOT NULL | Expense category |
| accommodation_type | VARCHAR(50) | NOT NULL | Accommodation type |
| amount | NUMERIC(19,4) | NOT NULL | Amount |
| currency | VARCHAR(3) | NOT NULL | Currency code |
| billing_period | VARCHAR(20) | NOT NULL | Billing period |
| effective_from | DATE | NOT NULL | Effective from date |
| effective_until | DATE | NULLABLE | Effective until date |
| source_record_id | UUID | FK → source_records.id, NULLABLE | Source reference |
| verification_status | VARCHAR(20) | NOT NULL, default 'unverified' | Verification status |

**Indexes**: `ix_living_cost_records_country_id`, `ix_living_cost_records_city`, `ix_living_cost_records_expense_category`, `ix_living_cost_records_verification_status`, `ix_living_cost_records_effective_dates`

**Check Constraints**:
- `ck_living_cost_amount_positive`: `amount > 0`
- `ck_living_cost_date_range`: `effective_until IS NULL OR effective_until >= effective_from`

**Foreign Keys**:
- `country_id` → `countries.id` (CASCADE DELETE)
- `source_record_id` → `source_records.id` (SET NULL)

---

### scholarships
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| course_id | UUID | FK → courses.id, NOT NULL | Reference to course |
| name | VARCHAR(200) | NOT NULL | Scholarship name |
| description | TEXT | NULLABLE | Description |
| amount | NUMERIC(19,4) | NOT NULL | Amount |
| currency | VARCHAR(3) | NOT NULL | Currency code |
| eligibility_description | TEXT | NULLABLE | Eligibility criteria |
| application_url | VARCHAR(500) | NULLABLE | Application URL |
| verification_status | VARCHAR(20) | NOT NULL, default 'unverified' | Verification status |
| source_record_id | UUID | FK → source_records.id, NULLABLE | Source reference |

**Indexes**: `ix_scholarships_course_id`, `ix_scholarships_verification_status`

**Foreign Keys**:
- `course_id` → `courses.id` (CASCADE DELETE)
- `source_record_id` → `source_records.id` (SET NULL)

---

### lenders
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| name | VARCHAR(200) | NOT NULL, UNIQUE | Lender name |
| country | VARCHAR(100) | NOT NULL | Lender country |
| website_url | VARCHAR(500) | NOT NULL | Official website |
| status | VARCHAR(20) | NOT NULL, default 'active' | Status |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |

**Indexes**: `ix_lenders_name`, `ix_lenders_country`

---

### loan_products
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| lender_id | UUID | FK → lenders.id, NOT NULL | Reference to lender |
| product_name | VARCHAR(200) | NOT NULL | Product name |
| currency | VARCHAR(3) | NOT NULL | Currency code |
| min_loan_amount | NUMERIC(19,4) | NOT NULL | Minimum loan amount |
| max_loan_amount | NUMERIC(19,4) | NOT NULL | Maximum loan amount |
| status | VARCHAR(20) | NOT NULL, default 'active' | Status |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, default now() | Last update timestamp |

**Indexes**: `ix_loan_products_lender_id`, `ix_loan_products_status`

**Foreign Keys**: `lender_id` → `lenders.id` (CASCADE DELETE)

---

### loan_term_versions
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| loan_product_id | UUID | FK → loan_products.id, NOT NULL | Reference to loan product |
| interest_rate_min | NUMERIC(9,6) | NOT NULL | Minimum interest rate (decimal) |
| interest_rate_max | NUMERIC(9,6) | NOT NULL | Maximum interest rate (decimal) |
| interest_type | VARCHAR(20) | NOT NULL | Interest type (fixed/floating/hybrid) |
| fixed_or_floating | VARCHAR(20) | NOT NULL | Fixed or floating |
| processing_fee | NUMERIC(19,4) | NOT NULL | Processing fee amount |
| collateral_requirement | VARCHAR(200) | NULLABLE | Collateral requirement description |
| moratorium_months | INTEGER | NOT NULL | Moratorium period in months |
| repayment_tenure_months | INTEGER | NOT NULL | Repayment tenure in months |
| interest_accrual_method | VARCHAR(30) | NOT NULL | Interest accrual method |
| capitalization_method | VARCHAR(30) | NOT NULL | Interest capitalization method |
| effective_from | DATE | NOT NULL | Effective from date |
| effective_until | DATE | NULLABLE | Effective until date |
| source_record_id | UUID | FK → source_records.id, NULLABLE | Source reference |
| verification_status | VARCHAR(20) | NOT NULL, default 'unverified' | Verification status |

**Indexes**: `ix_loan_term_versions_loan_product_id`, `ix_loan_term_versions_effective_dates`, `ix_loan_term_versions_verification_status`

**Check Constraints**:
- `ck_loan_interest_min_non_negative`: `interest_rate_min >= 0`
- `ck_loan_interest_max_gte_min`: `interest_rate_max >= interest_rate_min`
- `ck_loan_processing_fee_non_negative`: `processing_fee >= 0`
- `ck_loan_moratorium_non_negative`: `moratorium_months >= 0`
- `ck_loan_tenure_positive`: `repayment_tenure_months > 0`
- `ck_loan_term_date_range`: `effective_until IS NULL OR effective_until >= effective_from`

**Foreign Keys**:
- `loan_product_id` → `loan_products.id` (CASCADE DELETE)
- `source_record_id` → `source_records.id` (SET NULL)

---

### data_sources
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| source_name | VARCHAR(200) | NOT NULL | Source name |
| source_type | VARCHAR(50) | NOT NULL | Source type (official, third_party, estimated) |
| source_url | VARCHAR(500) | NOT NULL | Source URL |
| publisher | VARCHAR(200) | NOT NULL | Publisher name |
| trust_level | VARCHAR(20) | NOT NULL | Trust level (official, verified, estimated) |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |

**Indexes**: `ix_data_sources_source_type`, `ix_data_sources_trust_level`

---

### source_records
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| data_source_id | UUID | FK → data_sources.id, NOT NULL | Reference to data source |
| entity_type | VARCHAR(50) | NOT NULL | Entity type (university, course, tuition, etc.) |
| entity_id | VARCHAR(100) | NOT NULL | Entity identifier |
| retrieved_at | TIMESTAMPTZ | NOT NULL | Retrieval timestamp |
| published_at | TIMESTAMPTZ | NULLABLE | Publication date |
| verified_at | TIMESTAMPTZ | NULLABLE | Verification timestamp |
| valid_from | DATE | NULLABLE | Validity start date |
| valid_until | DATE | NULLABLE | Validity end date |
| verification_status | VARCHAR(20) | NOT NULL, default 'unverified' | Verification status |
| evidence_reference | TEXT | NULLABLE | Evidence reference |

**Indexes**: `ix_source_records_entity`, `ix_source_records_data_source_id`, `ix_source_records_verification_status`, `ix_source_records_valid_dates`

**Foreign Keys**: `data_source_id` → `data_sources.id` (CASCADE DELETE)

---

### exchange_rate_snapshots
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| base_currency | VARCHAR(3) | NOT NULL | Base currency code |
| quote_currency | VARCHAR(3) | NOT NULL | Quote currency code |
| exchange_rate | NUMERIC(20,10) | NOT NULL | Exchange rate |
| provider | VARCHAR(100) | NOT NULL | Rate provider |
| observed_at | TIMESTAMPTZ | NOT NULL | Observation timestamp |
| fetched_at | TIMESTAMPTZ | NOT NULL, default now() | Fetch timestamp |

**Indexes**: `ix_exchange_rate_snapshots_currencies`, `ix_exchange_rate_snapshots_observed_at`, `ix_exchange_rate_snapshots_provider`

**Unique Constraint**: `uq_exchange_rate_snapshot` on (base_currency, quote_currency, provider, observed_at)

**Check Constraints**: `ck_exchange_rate_positive`: `exchange_rate > 0`

---

### financial_plans
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| anonymous_plan_token | VARCHAR(64) | NOT NULL, UNIQUE | Anonymous token |
| course_id | UUID | FK → courses.id, NOT NULL | Reference to course |
| destination_currency | VARCHAR(3) | NOT NULL | Destination currency |
| display_currency | VARCHAR(3) | NOT NULL | Display currency |
| duration_months | INTEGER | NOT NULL | Study duration in months |
| savings | NUMERIC(19,4) | NOT NULL, default 0 | Personal savings |
| family_contribution | NUMERIC(19,4) | NOT NULL, default 0 | Family contribution |
| confirmed_scholarship | NUMERIC(19,4) | NOT NULL, default 0 | Confirmed scholarships |
| expected_loan_amount | NUMERIC(19,4) | NOT NULL, default 0 | Expected loan amount |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, default now() | Last update timestamp |

**Indexes**: `ix_financial_plans_anonymous_token`, `ix_financial_plans_course_id`

**Foreign Keys**: `course_id` → `courses.id`

---

### financial_scenarios
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| financial_plan_id | UUID | FK → financial_plans.id, NOT NULL | Reference to financial plan |
| scenario_name | VARCHAR(50) | NOT NULL | Scenario name |
| assumptions | JSONB | NOT NULL | Scenario assumptions |
| results | JSONB | NOT NULL | Scenario results |
| calculation_version | VARCHAR(20) | NOT NULL | Calculation engine version |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |

**Indexes**: `ix_financial_scenarios_plan_id`, `ix_financial_scenarios_name`

**Foreign Keys**: `financial_plan_id` → `financial_plans.id` (CASCADE DELETE)

---

### reports
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, default gen_random_uuid() | Unique identifier |
| financial_plan_id | UUID | FK → financial_plans.id, NOT NULL | Reference to financial plan |
| report_version | VARCHAR(20) | NOT NULL | Report version |
| report_storage_key | VARCHAR(500) | NOT NULL | Storage path/key |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Creation timestamp |

**Indexes**: `ix_reports_plan_id`, `ix_reports_created_at`

**Foreign Keys**: `financial_plan_id` → `financial_plans.id` (CASCADE DELETE)

---

## Enumerated Values

### verification_status
- `verified` - Officially verified from primary source
- `unverified` - Not yet verified
- `outdated` - Previously verified but may be outdated
- `estimated` - Estimated/derived value

### interest_type / fixed_or_floating
- `fixed` - Fixed interest rate
- `floating` - Floating/variable rate
- `hybrid` - Combination of fixed and floating

### interest_accrual_method
- `simple` - Simple interest
- `monthly_compounding` - Monthly compound interest
- `daily_compounding` - Daily compound interest

### capitalization_method
- `none` - No capitalization
- `at_moratorium_end` - Capitalize at end of moratorium
- `quarterly` - Quarterly capitalization
- `monthly` - Monthly capitalization

### status
- `active` - Active record
- `inactive` - Inactive/archived
- `draft` - Draft/unpublished

### source_type
- `university_official` - Official university source
- `lender_official` - Official lender source
- `government` - Government source
- `third_party` - Third-party aggregator
- `estimated` - Estimated/derived

### trust_level
- `official` - Official primary source
- `verified` - Verified secondary source
- `estimated` - Estimated/unverified

---

## Migration History

| Version | Description | Date |
|---------|-------------|------|
| 001_initial_schema | Initial schema with all tables | 2024-01-01 |

## Seed Data

The database is seeded with:
- 2 countries (USA, India)
- 10 universities in USA
- 15+ graduate courses
- 100+ living cost records across 10 cities
- 5 Indian lenders with 5 loan products
- 15+ data sources with verification metadata

Run seeds with: `python scripts/seed_all.py`