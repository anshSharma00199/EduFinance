from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from app.financial_engine.cost_models import BillingPeriod, calculate_total_tuition, project_tuition
from app.financial_engine.money import (
    quantize_money,
    safe_add,
    to_decimal,
)


class TuitionFrequency(StrEnum):
    ANNUAL = "annual"
    SEMESTER = "semester"
    QUARTER = "quarter"


@dataclass(frozen=True)
class TuitionProjection:
    academic_year: int
    year_label: str
    payments: list[Decimal]
    total_year_amount: Decimal
    currency: str
    billing_period: BillingPeriod
    growth_rate_applied: Decimal


@dataclass(frozen=True)
class TuitionBreakdown:
    projections: list[TuitionProjection]
    total_tuition: Decimal
    currency: str
    assumptions: list[str]


def calculate_tuition_projection(
    base_tuition: Decimal,
    duration_months: int,
    annual_growth_rate: Decimal,
    billing_period: BillingPeriod = BillingPeriod.ANNUAL,
    currency: str = "USD",
) -> TuitionBreakdown:
    if duration_months <= 0:
        raise ValueError("Duration must be positive")
    if base_tuition < 0:
        raise ValueError("Base tuition cannot be negative")
    if annual_growth_rate < 0:
        raise ValueError("Growth rate cannot be negative")

    academic_years = (duration_months + 11) // 12
    base = to_decimal(base_tuition)
    growth = to_decimal(annual_growth_rate)

    payments = project_tuition(base, growth, academic_years, billing_period)
    if billing_period == BillingPeriod.ANNUAL and duration_months % 12:
        payments[-1] = quantize_money(payments[-1] * (duration_months % 12) / 12, currency)
    total = calculate_total_tuition(payments)

    projections = []
    payment_idx = 0

    for year in range(academic_years):
        year_payments = []
        if billing_period == BillingPeriod.ANNUAL:
            year_payments = [payments[payment_idx]]
            payment_idx += 1
        elif billing_period == BillingPeriod.SEMESTER:
            year_payments = [payments[payment_idx], payments[payment_idx + 1]]
            payment_idx += 2
        elif billing_period == BillingPeriod.QUARTER:
            year_payments = payments[payment_idx:payment_idx + 4]
            payment_idx += 4

        elif billing_period == BillingPeriod.MONTHLY:
            year_payments = payments[payment_idx:payment_idx+12]
            payment_idx += 12
        year_total = Decimal("0")
        for p in year_payments:
            year_total = safe_add(year_total, p)

        projections.append(
            TuitionProjection(
                academic_year=year + 1,
                year_label=f"Year {year + 1}",
                payments=year_payments,
                total_year_amount=quantize_money(year_total, currency),
                currency=currency,
                billing_period=billing_period,
                growth_rate_applied=growth,
            )
        )

    assumptions = [
        f"Base tuition: {quantize_money(base, currency)} {currency} per {billing_period.value}",
        f"Annual growth rate: {growth * Decimal('100'):.4f}%",
        f"Duration: {duration_months} months ({academic_years} academic years)",
        f"Billing period: {billing_period.value}",
    ]

    return TuitionBreakdown(
        projections=projections,
        total_tuition=quantize_money(total, currency),
        currency=currency,
        assumptions=assumptions,
    )
