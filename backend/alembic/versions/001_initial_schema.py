"""Initial schema

Revision ID: 001_initial_schema
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def _uuid_col():
    """Return UUID column definition compatible with both PostgreSQL and SQLite."""
    # Use generic UUID type that works for both
    return sa.Column("id", sa.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()"))


def _fk_uuid(col_name, target_table):
    """Return UUID foreign key column definition."""
    return sa.Column(col_name, sa.UUID(as_uuid=True), sa.ForeignKey(f"{target_table}.id"), nullable=False)


def upgrade() -> None:
    # Get dialect to handle database-specific features
    bind = op.get_bind()
    dialect_name = bind.dialect.name
    is_sqlite = dialect_name == "sqlite"

    # Countries
    if is_sqlite:
        op.create_table(
            "countries",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("name", sa.String(100), nullable=False, unique=True),
            sa.Column("iso_code", sa.String(3), nullable=False, unique=True),
            sa.Column("currency_code", sa.String(3), nullable=False),
            sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        )
    else:
        op.create_table(
            "countries",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("name", sa.String(100), nullable=False, unique=True),
            sa.Column("iso_code", sa.String(3), nullable=False, unique=True),
            sa.Column("currency_code", sa.String(3), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        )

    # Universities
    if is_sqlite:
        op.create_table(
            "universities",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("country_id", sa.Text(), sa.ForeignKey("countries.id"), nullable=False),
            sa.Column("name", sa.String(200), nullable=False),
            sa.Column("slug", sa.String(250), nullable=False, unique=True),
            sa.Column("city", sa.String(100), nullable=False),
            sa.Column("website_url", sa.String(500), nullable=False),
            sa.Column("description", sa.String(2000), nullable=True),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        )
    else:
        op.create_table(
            "universities",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("country_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("countries.id"), nullable=False),
            sa.Column("name", sa.String(200), nullable=False),
            sa.Column("slug", sa.String(250), nullable=False, unique=True),
            sa.Column("city", sa.String(100), nullable=False),
            sa.Column("website_url", sa.String(500), nullable=False),
            sa.Column("description", sa.String(2000), nullable=True),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        )
    op.create_index("ix_universities_country_id", "universities", ["country_id"])
    op.create_index("ix_universities_slug", "universities", ["slug"])
    op.create_index("ix_universities_name", "universities", ["name"])

    # Courses
    if is_sqlite:
        op.create_table(
            "courses",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("university_id", sa.Text(), sa.ForeignKey("universities.id"), nullable=False),
            sa.Column("name", sa.String(200), nullable=False),
            sa.Column("slug", sa.String(250), nullable=False),
            sa.Column("degree_type", sa.String(100), nullable=False),
            sa.Column("field_of_study", sa.String(100), nullable=False),
            sa.Column("duration_months", sa.Integer(), nullable=False),
            sa.Column("study_mode", sa.String(50), nullable=False, server_default="full_time"),
            sa.Column("currency_code", sa.String(3), nullable=False, server_default="USD"),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        )
    else:
        op.create_table(
            "courses",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("university_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("universities.id"), nullable=False),
            sa.Column("name", sa.String(200), nullable=False),
            sa.Column("slug", sa.String(250), nullable=False),
            sa.Column("degree_type", sa.String(100), nullable=False),
            sa.Column("field_of_study", sa.String(100), nullable=False),
            sa.Column("duration_months", sa.Integer(), nullable=False),
            sa.Column("study_mode", sa.String(50), nullable=False, server_default="full_time"),
            sa.Column("currency_code", sa.String(3), nullable=False, server_default="USD"),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        )
    op.create_index("ix_courses_university_id", "courses", ["university_id"])
    op.create_index("ix_courses_slug", "courses", ["slug"])
    op.create_index("ix_courses_name", "courses", ["name"])
    op.create_index("ix_courses_field_of_study", "courses", ["field_of_study"])

    # Tuition Records
    tuition_cols = [
        sa.Column("academic_year", sa.String(20), nullable=False),
        sa.Column("fee_category", sa.String(50), nullable=False),
        sa.Column("amount", sa.Numeric(19, 4), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("billing_period", sa.String(20), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("effective_until", sa.Date(), nullable=True),
        sa.Column("verification_status", sa.String(20), nullable=False, server_default="unverified"),
        sa.Column("created_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_tuition_amount_positive"),
        sa.CheckConstraint("effective_until IS NULL OR effective_until >= effective_from", name="ck_tuition_date_range"),
    ]

    if is_sqlite:
        op.create_table(
            "tuition_records",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("course_id", sa.Text(), sa.ForeignKey("courses.id"), nullable=False),
            *tuition_cols,
        )
    else:
        op.create_table(
            "tuition_records",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("course_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("courses.id"), nullable=False),
            *tuition_cols,
        )
    op.create_index("ix_tuition_records_course_id", "tuition_records", ["course_id"])
    op.create_index("ix_tuition_records_academic_year", "tuition_records", ["academic_year"])
    op.create_index("ix_tuition_records_verification_status", "tuition_records", ["verification_status"])
    op.create_index("ix_tuition_records_effective_dates", "tuition_records", ["effective_from", "effective_until"])

    # Living Cost Records
    living_cost_cols = [
        sa.Column("city", sa.String(100), nullable=False),
        sa.Column("expense_category", sa.String(50), nullable=False),
        sa.Column("accommodation_type", sa.String(50), nullable=False),
        sa.Column("amount", sa.Numeric(19, 4), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("billing_period", sa.String(20), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("effective_until", sa.Date(), nullable=True),
        sa.Column("source_record_id", sa.Text() if is_sqlite else postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("verification_status", sa.String(20), nullable=False, server_default="unverified"),
        sa.CheckConstraint("amount > 0", name="ck_living_cost_amount_positive"),
        sa.CheckConstraint("effective_until IS NULL OR effective_until >= effective_from", name="ck_living_cost_date_range"),
    ]

    if is_sqlite:
        op.create_table(
            "living_cost_records",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("country_id", sa.Text(), sa.ForeignKey("countries.id"), nullable=False),
            *living_cost_cols,
        )
    else:
        op.create_table(
            "living_cost_records",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("country_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("countries.id"), nullable=False),
            *living_cost_cols,
        )
    op.create_index("ix_living_cost_records_country_id", "living_cost_records", ["country_id"])
    op.create_index("ix_living_cost_records_city", "living_cost_records", ["city"])
    op.create_index("ix_living_cost_records_expense_category", "living_cost_records", ["expense_category"])
    op.create_index("ix_living_cost_records_verification_status", "living_cost_records", ["verification_status"])
    op.create_index("ix_living_cost_records_effective_dates", "living_cost_records", ["effective_from", "effective_until"])

    # Scholarships
    scholarship_cols = [
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("amount", sa.Numeric(19, 4), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("eligibility_description", sa.Text(), nullable=True),
        sa.Column("application_url", sa.String(500), nullable=True),
        sa.Column("verification_status", sa.String(20), nullable=False, server_default="unverified"),
    ]

    if is_sqlite:
        op.create_table(
            "scholarships",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("course_id", sa.Text(), sa.ForeignKey("courses.id"), nullable=False),
            *scholarship_cols,
        )
    else:
        op.create_table(
            "scholarships",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("course_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("courses.id"), nullable=False),
            *scholarship_cols,
        )
    op.create_index("ix_scholarships_course_id", "scholarships", ["course_id"])
    op.create_index("ix_scholarships_verification_status", "scholarships", ["verification_status"])

    # Lenders
    if is_sqlite:
        op.create_table(
            "lenders",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("name", sa.String(200), nullable=False, unique=True),
            sa.Column("country", sa.String(100), nullable=False),
            sa.Column("website_url", sa.String(500), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        )
    else:
        op.create_table(
            "lenders",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("name", sa.String(200), nullable=False, unique=True),
            sa.Column("country", sa.String(100), nullable=False),
            sa.Column("website_url", sa.String(500), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        )
    op.create_index("ix_lenders_name", "lenders", ["name"])
    op.create_index("ix_lenders_country", "lenders", ["country"])

    # Loan Products
    loan_product_cols = [
        sa.Column("product_name", sa.String(200), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("min_loan_amount", sa.Numeric(19, 4), nullable=False),
        sa.Column("max_loan_amount", sa.Numeric(19, 4), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
    ]

    if is_sqlite:
        op.create_table(
            "loan_products",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("lender_id", sa.Text(), sa.ForeignKey("lenders.id"), nullable=False),
            *loan_product_cols,
        )
    else:
        op.create_table(
            "loan_products",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("lender_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("lenders.id"), nullable=False),
            *loan_product_cols,
        )
    op.create_index("ix_loan_products_lender_id", "loan_products", ["lender_id"])
    op.create_index("ix_loan_products_status", "loan_products", ["status"])

    # Loan Term Versions
    loan_term_cols = [
        sa.Column("interest_rate_min", sa.Numeric(9, 6), nullable=False),
        sa.Column("interest_rate_max", sa.Numeric(9, 6), nullable=False),
        sa.Column("interest_type", sa.String(20), nullable=False),
        sa.Column("fixed_or_floating", sa.String(20), nullable=False),
        sa.Column("processing_fee", sa.Numeric(19, 4), nullable=False),
        sa.Column("collateral_requirement", sa.String(200), nullable=True),
        sa.Column("moratorium_months", sa.Integer(), nullable=False),
        sa.Column("repayment_tenure_months", sa.Integer(), nullable=False),
        sa.Column("interest_accrual_method", sa.String(30), nullable=False),
        sa.Column("capitalization_method", sa.String(30), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("effective_until", sa.Date(), nullable=True),
        sa.Column("source_record_id", sa.Text() if is_sqlite else postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("verification_status", sa.String(20), nullable=False, server_default="unverified"),
        sa.CheckConstraint("interest_rate_min >= 0", name="ck_loan_interest_min_non_negative"),
        sa.CheckConstraint("interest_rate_max >= interest_rate_min", name="ck_loan_interest_max_gte_min"),
        sa.CheckConstraint("processing_fee >= 0", name="ck_loan_processing_fee_non_negative"),
        sa.CheckConstraint("moratorium_months >= 0", name="ck_loan_moratorium_non_negative"),
        sa.CheckConstraint("repayment_tenure_months > 0", name="ck_loan_tenure_positive"),
        sa.CheckConstraint("effective_until IS NULL OR effective_until >= effective_from", name="ck_loan_term_date_range"),
    ]

    if is_sqlite:
        op.create_table(
            "loan_term_versions",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("loan_product_id", sa.Text(), sa.ForeignKey("loan_products.id"), nullable=False),
            *loan_term_cols,
        )
    else:
        op.create_table(
            "loan_term_versions",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("loan_product_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("loan_products.id"), nullable=False),
            *loan_term_cols,
        )
    op.create_index("ix_loan_term_versions_loan_product_id", "loan_term_versions", ["loan_product_id"])
    op.create_index("ix_loan_term_versions_effective_dates", "loan_term_versions", ["effective_from", "effective_until"])
    op.create_index("ix_loan_term_versions_verification_status", "loan_term_versions", ["verification_status"])

    # Data Sources
    if is_sqlite:
        op.create_table(
            "data_sources",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("source_name", sa.String(200), nullable=False),
            sa.Column("source_type", sa.String(50), nullable=False),
            sa.Column("source_url", sa.String(500), nullable=False),
            sa.Column("publisher", sa.String(200), nullable=False),
            sa.Column("trust_level", sa.String(20), nullable=False),
            sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        )
    else:
        op.create_table(
            "data_sources",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("source_name", sa.String(200), nullable=False),
            sa.Column("source_type", sa.String(50), nullable=False),
            sa.Column("source_url", sa.String(500), nullable=False),
            sa.Column("publisher", sa.String(200), nullable=False),
            sa.Column("trust_level", sa.String(20), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        )
    op.create_index("ix_data_sources_source_type", "data_sources", ["source_type"])
    op.create_index("ix_data_sources_trust_level", "data_sources", ["trust_level"])

    # Source Records
    source_record_cols = [
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.String(100), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(), nullable=True),
        sa.Column("verified_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(), nullable=True),
        sa.Column("valid_from", sa.Date(), nullable=True),
        sa.Column("valid_until", sa.Date(), nullable=True),
        sa.Column("verification_status", sa.String(20), nullable=False, server_default="unverified"),
        sa.Column("evidence_reference", sa.Text(), nullable=True),
    ]

    if is_sqlite:
        op.create_table(
            "source_records",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("data_source_id", sa.Text(), sa.ForeignKey("data_sources.id"), nullable=False),
            *source_record_cols,
        )
    else:
        op.create_table(
            "source_records",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("data_source_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("data_sources.id"), nullable=False),
            *source_record_cols,
        )
    op.create_index("ix_source_records_entity", "source_records", ["entity_type", "entity_id"])
    op.create_index("ix_source_records_data_source_id", "source_records", ["data_source_id"])
    op.create_index("ix_source_records_verification_status", "source_records", ["verification_status"])
    op.create_index("ix_source_records_valid_dates", "source_records", ["valid_from", "valid_until"])

    # Add foreign keys to source_records now that the table exists
    if not is_sqlite:
        op.create_foreign_key("fk_living_cost_records_source_record_id", "living_cost_records", "source_records", ["source_record_id"], ["id"])
        op.create_foreign_key("fk_loan_term_versions_source_record_id", "loan_term_versions", "source_records", ["source_record_id"], ["id"])

    # Exchange Rate Snapshots
    exchange_rate_cols = [
        sa.Column("base_currency", sa.String(3), nullable=False),
        sa.Column("quote_currency", sa.String(3), nullable=False),
        sa.Column("exchange_rate", sa.Numeric(20, 10), nullable=False),
        sa.Column("provider", sa.String(100), nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.CheckConstraint("exchange_rate > 0", name="ck_exchange_rate_positive"),
    ]

    if is_sqlite:
        op.create_table(
            "exchange_rate_snapshots",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            *exchange_rate_cols,
        )
    else:
        op.create_table(
            "exchange_rate_snapshots",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            *exchange_rate_cols,
        )
    op.create_index("ix_exchange_rate_snapshots_currencies", "exchange_rate_snapshots", ["base_currency", "quote_currency"])
    op.create_index("ix_exchange_rate_snapshots_observed_at", "exchange_rate_snapshots", ["observed_at"])
    op.create_index("ix_exchange_rate_snapshots_provider", "exchange_rate_snapshots", ["provider"])
    if not is_sqlite:
        op.create_unique_constraint("uq_exchange_rate_snapshot", "exchange_rate_snapshots", ["base_currency", "quote_currency", "provider", "observed_at"])

    # Financial Plans
    financial_plan_cols = [
        sa.Column("anonymous_plan_token", sa.String(64), nullable=False, unique=True),
        sa.Column("destination_currency", sa.String(3), nullable=False),
        sa.Column("display_currency", sa.String(3), nullable=False),
        sa.Column("duration_months", sa.Integer(), nullable=False),
        sa.Column("savings", sa.Numeric(19, 4), nullable=False, server_default="0"),
        sa.Column("family_contribution", sa.Numeric(19, 4), nullable=False, server_default="0"),
        sa.Column("confirmed_scholarship", sa.Numeric(19, 4), nullable=False, server_default="0"),
        sa.Column("expected_loan_amount", sa.Numeric(19, 4), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
    ]

    if is_sqlite:
        op.create_table(
            "financial_plans",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("course_id", sa.Text(), sa.ForeignKey("courses.id"), nullable=False),
            *financial_plan_cols,
        )
    else:
        op.create_table(
            "financial_plans",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("course_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("courses.id"), nullable=False),
            *financial_plan_cols,
        )
    op.create_index("ix_financial_plans_anonymous_token", "financial_plans", ["anonymous_plan_token"])
    op.create_index("ix_financial_plans_course_id", "financial_plans", ["course_id"])

    # Financial Scenarios
    financial_scenario_cols = [
        sa.Column("scenario_name", sa.String(50), nullable=False),
        sa.Column("assumptions", sa.JSON().with_variant(postgresql.JSONB(), "postgresql") if not is_sqlite else sa.JSON(), nullable=False),
        sa.Column("results", sa.JSON().with_variant(postgresql.JSONB(), "postgresql") if not is_sqlite else sa.JSON(), nullable=False),
        sa.Column("calculation_version", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
    ]

    if is_sqlite:
        op.create_table(
            "financial_scenarios",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("financial_plan_id", sa.Text(), sa.ForeignKey("financial_plans.id"), nullable=False),
            *financial_scenario_cols,
        )
    else:
        op.create_table(
            "financial_scenarios",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("financial_plan_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("financial_plans.id"), nullable=False),
            *financial_scenario_cols,
        )
    op.create_index("ix_financial_scenarios_plan_id", "financial_scenarios", ["financial_plan_id"])
    op.create_index("ix_financial_scenarios_name", "financial_scenarios", ["scenario_name"])

    # Reports
    report_cols = [
        sa.Column("report_version", sa.String(20), nullable=False),
        sa.Column("report_storage_key", sa.String(500), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True) if not is_sqlite else sa.DateTime(),
                  server_default=sa.func.now() if not is_sqlite else sa.text("CURRENT_TIMESTAMP"), nullable=False),
    ]

    if is_sqlite:
        op.create_table(
            "reports",
            sa.Column("id", sa.Text(), primary_key=True, server_default=sa.text("(lower(hex(randomblob(16))))")),
            sa.Column("financial_plan_id", sa.Text(), sa.ForeignKey("financial_plans.id"), nullable=False),
            *report_cols,
        )
    else:
        op.create_table(
            "reports",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
            sa.Column("financial_plan_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("financial_plans.id"), nullable=False),
            *report_cols,
        )
    op.create_index("ix_reports_plan_id", "reports", ["financial_plan_id"])
    op.create_index("ix_reports_created_at", "reports", ["created_at"])


def downgrade() -> None:
    op.drop_table("reports")
    op.drop_table("financial_scenarios")
    op.drop_table("financial_plans")
    op.drop_table("exchange_rate_snapshots")
    op.drop_table("source_records")
    op.drop_table("data_sources")
    op.drop_table("loan_term_versions")
    op.drop_table("loan_products")
    op.drop_table("lenders")
    op.drop_table("scholarships")
    op.drop_table("living_cost_records")
    op.drop_table("tuition_records")
    op.drop_table("courses")
    op.drop_table("universities")
    op.drop_table("countries")
