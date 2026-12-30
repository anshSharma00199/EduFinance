from dataclasses import dataclass, replace
from decimal import Decimal
from enum import StrEnum
from typing import cast

from app.financial_engine.cost_models import (
    BillingPeriod,
    ExpenseRecord,
    LivingCostProjection,
    project_living_cost,
)
from app.financial_engine.currency import ExchangeRate, convert_currency
from app.financial_engine.money import (
    quantize_money,
    safe_add,
)
from app.financial_engine.tuition import (
    TuitionBreakdown,
    calculate_tuition_projection,
)


class ExpenseCategory(StrEnum):
    TUITION = "tuition"
    LIVING_EXPENSES = "living_expenses"
    INSURANCE = "insurance"
    TRAVEL = "travel"
    VISA_FEES = "visa_fees"
    BOOKS_SUPPLIES = "books_supplies"
    EMERGENCY_RESERVE = "emergency_reserve"
    ONE_TIME_FEES = "one_time_fees"


@dataclass(frozen=True)
class EducationCostResult:
    total_cost: Decimal
    currency: str
    destination_currency: str
    tuition_breakdown: TuitionBreakdown
    living_cost_breakdown: list[LivingCostProjection]
    expense_records: list[ExpenseRecord]
    exchange_rate: ExchangeRate
    assumptions: list[str]
    warnings: list[str]
    calculation_version: str


def calculate_education_cost(
    base_tuition: Decimal,
    duration_months: int,
    annual_tuition_growth: Decimal,
    annual_living_cost_growth: Decimal,
    monthly_living_cost: Decimal,
    accommodation_type: str,
    display_currency: str,
    exchange_rate: ExchangeRate,
    include_emergency_reserve: bool = True,
    emergency_reserve_percent: Decimal = Decimal("0.05"),
    insurance_annual: Decimal = Decimal("0"),
    travel_one_time: Decimal = Decimal("0"),
    visa_fees_one_time: Decimal = Decimal("0"),
    books_supplies_annual: Decimal = Decimal("0"),
    one_time_fees: Decimal = Decimal("0"),
) -> EducationCostResult:
    if duration_months <= 0:
        raise ValueError("Duration must be positive")
    if base_tuition < 0:
        raise ValueError("Base tuition cannot be negative")
    if monthly_living_cost < 0:
        raise ValueError("Monthly living cost cannot be negative")
    if annual_tuition_growth < 0:
        raise ValueError("Tuition growth rate cannot be negative")
    if annual_living_cost_growth < 0:
        raise ValueError("Living cost growth rate cannot be negative")

    warnings = []
    assumptions = []

    # Tuition projection
    tuition_breakdown = calculate_tuition_projection(
        base_tuition=base_tuition,
        duration_months=duration_months,
        annual_growth_rate=annual_tuition_growth,
        billing_period=BillingPeriod.ANNUAL,
        currency=exchange_rate.base_currency,
    )
    assumptions.extend(tuition_breakdown.assumptions)

    # Living cost projection
    academic_years = (duration_months + 11) // 12
    living_projections = cast(
        list[LivingCostProjection],
        project_living_cost(
            initial_monthly=monthly_living_cost,
            annual_inflation_rate=annual_living_cost_growth,
            duration_years=academic_years,
        ),
    )
    if duration_months % 12:
        months = duration_months % 12
        last = living_projections[-1]
        living_projections[-1] = replace(last, months_in_year=months, annual_amount=last.monthly_amount * months)
        assumptions.append("Partial years prorate annual tuition and living costs by month")
    assumptions.append(
        f"Monthly living cost: {quantize_money(monthly_living_cost, exchange_rate.base_currency)} {exchange_rate.base_currency} ({accommodation_type})"
    )
    assumptions.append(f"Annual living cost inflation: {annual_living_cost_growth * Decimal('100'):.4f}%")

    # Convert tuition to display currency
    tuition_records = []
    for proj in tuition_breakdown.projections:
        for _i, payment in enumerate(proj.payments):
            converted = convert_currency(payment, exchange_rate, display_currency)
            tuition_records.append(
                ExpenseRecord(
                    category=ExpenseCategory.TUITION.value,
                    original_amount=payment,
                    original_currency=exchange_rate.base_currency,
                    converted_amount=converted.converted_amount,
                    display_currency=display_currency,
                    frequency="annual" if len(proj.payments) == 1 else "semester",
                    study_period=f"Year {proj.academic_year}",
                    projected_amount=converted.converted_amount,
                    exchange_rate=exchange_rate.rate,
                    exchange_rate_date=exchange_rate.observed_at,
                    source_reference=None,
                    is_estimated=False,
                )
            )

    # Convert living costs to display currency
    living_records = []
    for proj in living_projections:  # type: ignore[assignment,attr-defined]
        converted = convert_currency(proj.annual_amount, exchange_rate, display_currency)  # type: ignore[attr-defined]
        living_records.append(
            ExpenseRecord(
                category=ExpenseCategory.LIVING_EXPENSES.value,
                original_amount=proj.annual_amount,  # type: ignore[attr-defined]
                original_currency=exchange_rate.base_currency,
                converted_amount=converted.converted_amount,
                display_currency=display_currency,
                frequency="annual",
                study_period=f"Year {proj.year}",  # type: ignore[attr-defined]
                projected_amount=converted.converted_amount,
                exchange_rate=exchange_rate.rate,
                exchange_rate_date=exchange_rate.observed_at,
                source_reference=None,
                is_estimated=True,
            )
        )

    # Insurance
    insurance_records = []
    if insurance_annual > 0:
        for year in range(1, academic_years + 1):
            converted = convert_currency(insurance_annual, exchange_rate, display_currency)
            insurance_records.append(
                ExpenseRecord(
                    category=ExpenseCategory.INSURANCE.value,
                    original_amount=insurance_annual,
                    original_currency=exchange_rate.base_currency,
                    converted_amount=converted.converted_amount,
                    display_currency=display_currency,
                    frequency="annual",
                    study_period=f"Year {year}",
                    projected_amount=converted.converted_amount,
                    exchange_rate=exchange_rate.rate,
                    exchange_rate_date=exchange_rate.observed_at,
                    source_reference=None,
                    is_estimated=True,
                )
            )
        assumptions.append(f"Annual health insurance: {quantize_money(insurance_annual, exchange_rate.base_currency)} {exchange_rate.base_currency}")

    # Travel
    travel_records = []
    if travel_one_time > 0:
        converted = convert_currency(travel_one_time, exchange_rate, display_currency)
        travel_records.append(
            ExpenseRecord(
                category=ExpenseCategory.TRAVEL.value,
                original_amount=travel_one_time,
                original_currency=exchange_rate.base_currency,
                converted_amount=converted.converted_amount,
                display_currency=display_currency,
                frequency="one_time",
                study_period="Pre-departure",
                projected_amount=converted.converted_amount,
                exchange_rate=exchange_rate.rate,
                exchange_rate_date=exchange_rate.observed_at,
                source_reference=None,
                is_estimated=True,
            )
        )
        assumptions.append(f"One-time travel cost: {quantize_money(travel_one_time, exchange_rate.base_currency)} {exchange_rate.base_currency}")

    # Visa fees
    visa_records = []
    if visa_fees_one_time > 0:
        converted = convert_currency(visa_fees_one_time, exchange_rate, display_currency)
        visa_records.append(
            ExpenseRecord(
                category=ExpenseCategory.VISA_FEES.value,
                original_amount=visa_fees_one_time,
                original_currency=exchange_rate.base_currency,
                converted_amount=converted.converted_amount,
                display_currency=display_currency,
                frequency="one_time",
                study_period="Pre-departure",
                projected_amount=converted.converted_amount,
                exchange_rate=exchange_rate.rate,
                exchange_rate_date=exchange_rate.observed_at,
                source_reference=None,
                is_estimated=True,
            )
        )
        assumptions.append(f"Visa fees: {quantize_money(visa_fees_one_time, exchange_rate.base_currency)} {exchange_rate.base_currency}")

    # Books & supplies
    books_records = []
    if books_supplies_annual > 0:
        for year in range(1, academic_years + 1):
            converted = convert_currency(books_supplies_annual, exchange_rate, display_currency)
            books_records.append(
                ExpenseRecord(
                    category=ExpenseCategory.BOOKS_SUPPLIES.value,
                    original_amount=books_supplies_annual,
                    original_currency=exchange_rate.base_currency,
                    converted_amount=converted.converted_amount,
                    display_currency=display_currency,
                    frequency="annual",
                    study_period=f"Year {year}",
                    projected_amount=converted.converted_amount,
                    exchange_rate=exchange_rate.rate,
                    exchange_rate_date=exchange_rate.observed_at,
                    source_reference=None,
                    is_estimated=True,
                )
            )
        assumptions.append(f"Annual books & supplies: {quantize_money(books_supplies_annual, exchange_rate.base_currency)} {exchange_rate.base_currency}")

    # One-time fees
    one_time_records = []
    if one_time_fees > 0:
        converted = convert_currency(one_time_fees, exchange_rate, display_currency)
        one_time_records.append(
            ExpenseRecord(
                category=ExpenseCategory.ONE_TIME_FEES.value,
                original_amount=one_time_fees,
                original_currency=exchange_rate.base_currency,
                converted_amount=converted.converted_amount,
                display_currency=display_currency,
                frequency="one_time",
                study_period="Pre-departure",
                projected_amount=converted.converted_amount,
                exchange_rate=exchange_rate.rate,
                exchange_rate_date=exchange_rate.observed_at,
                source_reference=None,
                is_estimated=True,
            )
        )
        assumptions.append(f"One-time university fees: {quantize_money(one_time_fees, exchange_rate.base_currency)} {exchange_rate.base_currency}")

    # Emergency reserve
    emergency_records = []
    subtotal_before_reserve = sum(
        (item.converted_amount for item in tuition_records + living_records + insurance_records +
        travel_records + visa_records + books_records + one_time_records), Decimal(0)
    )
    if include_emergency_reserve and emergency_reserve_percent > 0:
        reserve_amount = subtotal_before_reserve * emergency_reserve_percent
        emergency_records.append(
            ExpenseRecord(
                category=ExpenseCategory.EMERGENCY_RESERVE.value,
                original_amount=reserve_amount / exchange_rate.rate,
                original_currency=exchange_rate.base_currency,
                converted_amount=quantize_money(reserve_amount, display_currency),
                display_currency=display_currency,
                frequency="one_time",
                study_period="Emergency reserve",
                projected_amount=quantize_money(reserve_amount, display_currency),
                exchange_rate=exchange_rate.rate,
                exchange_rate_date=exchange_rate.observed_at,
                source_reference=None,
                is_estimated=True,
            )
        )
        assumptions.append(f"Emergency reserve: {emergency_reserve_percent * Decimal('100'):.2f}% of subtotal")

    all_records = (
        tuition_records + living_records + insurance_records + travel_records +
        visa_records + books_records + one_time_records + emergency_records
    )

    total_cost = Decimal("0")
    for record in all_records:
        total_cost = safe_add(total_cost, record.converted_amount)

    total_cost = quantize_money(total_cost, display_currency)

    assumptions.extend([
        f"Exchange rate: 1 {exchange_rate.base_currency} = {exchange_rate.rate} {exchange_rate.quote_currency} (as of {exchange_rate.observed_at})",
        f"Display currency: {display_currency}",
        "Calculation version: 1.0.0",
    ])

    if exchange_rate.provider == "manual":
        warnings.append("Using manually provided exchange rate. Actual rate at time of payment may differ.")

    return EducationCostResult(
        total_cost=total_cost,
        currency=display_currency,
        destination_currency=exchange_rate.base_currency,
        tuition_breakdown=tuition_breakdown,
        living_cost_breakdown=living_projections,
        expense_records=all_records,
        exchange_rate=exchange_rate,
        assumptions=assumptions,
        warnings=warnings,
        calculation_version="1.0.0",
    )
