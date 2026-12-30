from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from app.financial_engine.constants import MONTHS_PER_YEAR
from app.financial_engine.money import (
    quantize_money,
    safe_add,
    to_decimal,
)


class BillingPeriod(StrEnum):
    ANNUAL = "annual"
    SEMESTER = "semester"
    QUARTER = "quarter"
    MONTHLY = "monthly"
    ONE_TIME = "one_time"


@dataclass(frozen=True)
class TuitionPayment:
    academic_year: int
    period: int
    amount: Decimal
    currency: str
    billing_period: BillingPeriod
    due_date: str | None = None


@dataclass(frozen=True)
class LivingCostProjection:
    year: int
    category: str
    monthly_amount: Decimal
    annual_amount: Decimal
    currency: str
    months_in_year: int = MONTHS_PER_YEAR


@dataclass(frozen=True)
class OneTimeExpense:
    category: str
    amount: Decimal
    currency: str
    description: str
    year_incurred: int


@dataclass(frozen=True)
class ExpenseRecord:
    category: str
    original_amount: Decimal
    original_currency: str
    converted_amount: Decimal
    display_currency: str
    frequency: str
    study_period: str
    projected_amount: Decimal
    exchange_rate: Decimal
    exchange_rate_date: str
    source_reference: str | None
    is_estimated: bool


def project_tuition(
    initial_amount: Decimal,
    annual_growth_rate: Decimal,
    academic_years: int,
    billing_period: BillingPeriod = BillingPeriod.ANNUAL,
) -> list[Decimal]:
    if academic_years <= 0:
        raise ValueError("Academic years must be positive")
    if initial_amount < 0:
        raise ValueError("Initial tuition amount cannot be negative")
    if annual_growth_rate < 0:
        raise ValueError("Growth rate cannot be negative")

    initial = to_decimal(initial_amount)
    growth = to_decimal(annual_growth_rate)
    payments = []

    for year in range(academic_years):
        year_amount = initial * (Decimal("1") + growth) ** year
        if billing_period == BillingPeriod.ANNUAL:
            payments.append(quantize_money(year_amount))
        elif billing_period == BillingPeriod.SEMESTER:
            semester_amount = year_amount / Decimal("2")
            payments.extend([quantize_money(semester_amount)] * 2)
        elif billing_period == BillingPeriod.QUARTER:
            quarter_amount = year_amount / Decimal("4")
            payments.extend([quantize_money(quarter_amount)] * 4)
        elif billing_period == BillingPeriod.MONTHLY:
            monthly_amount = year_amount / Decimal(str(MONTHS_PER_YEAR))
            payments.extend([quantize_money(monthly_amount)] * MONTHS_PER_YEAR)
        else:
            payments.append(quantize_money(year_amount))

    return payments


def project_living_cost(
    initial_monthly: Decimal,
    annual_inflation_rate: Decimal,
    duration_years: int,
    months_per_year: int = MONTHS_PER_YEAR,
) -> list[LivingCostProjection]:
    if duration_years <= 0:
        raise ValueError("Duration years must be positive")
    if initial_monthly < 0:
        raise ValueError("Initial monthly amount cannot be negative")
    if annual_inflation_rate < 0:
        raise ValueError("Inflation rate cannot be negative")

    initial = to_decimal(initial_monthly)
    inflation = to_decimal(annual_inflation_rate)
    projections = []

    for year in range(duration_years):
        year_monthly = initial * (Decimal("1") + inflation) ** year
        year_annual = year_monthly * Decimal(str(months_per_year))
        projections.append(
            LivingCostProjection(
                year=year + 1,
                category="living_expenses",
                monthly_amount=quantize_money(year_monthly),
                annual_amount=quantize_money(year_annual),
                currency="USD",
                months_in_year=months_per_year,
            )
        )

    return projections


def calculate_total_tuition(
    payments: list[Decimal],
) -> Decimal:
    total = Decimal("0")
    for payment in payments:
        total = safe_add(total, payment)
    return total


def calculate_total_living_cost(
    projections: list[LivingCostProjection],
) -> Decimal:
    total = Decimal("0")
    for proj in projections:
        total = safe_add(total, proj.annual_amount)
    return total
