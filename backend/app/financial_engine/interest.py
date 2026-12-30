from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from app.financial_engine.constants import DAYS_PER_YEAR_365
from app.financial_engine.loan_models import CapitalizationMethod, InterestAccrualMethod, LoanTerms
from app.financial_engine.money import (
    quantize_money,
    safe_add,
    to_decimal,
)

if TYPE_CHECKING:
    from app.financial_engine.disbursement import DisbursementSchedule


@dataclass(frozen=True)
class InterestCalculationResult:
    total_interest: Decimal
    capitalized_interest: Decimal
    remaining_principal: Decimal
    monthly_rate: Decimal
    assumptions: list[str]


def calculate_monthly_rate(annual_rate: Decimal, method: InterestAccrualMethod = InterestAccrualMethod.SIMPLE) -> Decimal:
    rate = to_decimal(annual_rate)
    if method == InterestAccrualMethod.SIMPLE or method == InterestAccrualMethod.MONTHLY_COMPOUNDING:
        return rate / Decimal("12")
    elif method == InterestAccrualMethod.DAILY_COMPOUNDING:
        return rate / Decimal("365")
    return rate / Decimal("12")


def calculate_simple_interest(
    principal: Decimal,
    annual_rate: Decimal,
    days: int,
    day_count: int = DAYS_PER_YEAR_365,
) -> Decimal:
    if days <= 0:
        return Decimal("0")
    principal = to_decimal(principal)
    rate = to_decimal(annual_rate)
    return quantize_money(principal * rate * Decimal(str(days)) / Decimal(str(day_count)))


def calculate_monthly_compounded_interest(
    principal: Decimal,
    monthly_rate: Decimal,
    months: int,
) -> Decimal:
    if months <= 0:
        return Decimal("0")
    principal = to_decimal(principal)
    rate = to_decimal(monthly_rate)
    return quantize_money(principal * ((Decimal("1") + rate) ** months - Decimal("1")))


def calculate_moratorium_interest(
    terms: LoanTerms,
    disbursement_schedule: DisbursementSchedule,
) -> InterestCalculationResult:
    assumptions = [
        f"Interest accrual method: {terms.interest_accrual_method.value}",
        f"Capitalization method: {terms.capitalization_method.value}",
        f"Moratorium period: {terms.moratorium_months} months",
        f"Day count convention: {DAYS_PER_YEAR_365} days/year",
    ]

    monthly_rate = calculate_monthly_rate(terms.annual_interest_rate, terms.interest_accrual_method)
    moratorium_end_date = date.today()

    total_interest = Decimal("0")
    for disb in disbursement_schedule.disbursements:
        days = (moratorium_end_date - disb.interest_start_date).days
        if days <= 0:
            continue
        interest = calculate_simple_interest(
            disb.amount, disb.applicable_rate, days, DAYS_PER_YEAR_365
        )
        total_interest = safe_add(total_interest, interest)

    capitalized = Decimal("0")
    if terms.capitalization_method == CapitalizationMethod.AT_MORATORIUM_END:
        capitalized = total_interest
    elif terms.capitalization_method == CapitalizationMethod.MONTHLY:
        for disb in disbursement_schedule.disbursements:
            months = terms.moratorium_months
            if months > 0:
                interest = calculate_monthly_compounded_interest(disb.amount, monthly_rate, months)
                capitalized = safe_add(capitalized, interest)
    elif terms.capitalization_method == CapitalizationMethod.QUARTERLY:
        quarters = terms.moratorium_months // 3
        for disb in disbursement_schedule.disbursements:
            if quarters > 0:
                quarterly_rate = terms.annual_interest_rate / Decimal("4")
                interest = calculate_monthly_compounded_interest(disb.amount, quarterly_rate, quarters * 3)
                capitalized = safe_add(capitalized, interest)

    remaining_principal = safe_add(terms.principal, capitalized)

    return InterestCalculationResult(
        total_interest=quantize_money(total_interest, terms.currency),
        capitalized_interest=quantize_money(capitalized, terms.currency),
        remaining_principal=quantize_money(remaining_principal, terms.currency),
        monthly_rate=quantize_money(monthly_rate, terms.currency),
        assumptions=assumptions,
    )
