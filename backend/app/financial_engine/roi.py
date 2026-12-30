from dataclasses import dataclass
from decimal import Decimal

from app.financial_engine.money import (
    quantize_money,
    safe_add,
    safe_subtract,
)


@dataclass(frozen=True)
class CashFlowEntry:
    period: int
    period_label: str
    income: Decimal
    living_expenses: Decimal
    loan_emi: Decimal
    net_cash_flow: Decimal
    cumulative_cash_flow: Decimal


@dataclass(frozen=True)
class ROIResult:
    monthly_emi: Decimal
    estimated_monthly_surplus: Decimal
    total_repayment: Decimal
    total_interest: Decimal
    cash_flow_projection: list[CashFlowEntry]
    break_even_month: int | None
    assumptions: list[str]
    warnings: list[str]
    calculation_version: str


def calculate_roi(
    education_cost: Decimal,
    loan_amount: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
    estimated_take_home_monthly_income: Decimal,
    monthly_living_expenses: Decimal,
    employment_delay_months: int,
    currency: str = "INR",
    study_duration_months: int = 24,
    income_growth_rate: Decimal = Decimal("0"),
    expense_inflation_rate: Decimal = Decimal("0"),
) -> ROIResult:
    if tenure_months <= 0:
        raise ValueError("Tenure must be positive")
    if loan_amount < 0:
        raise ValueError("Loan amount cannot be negative")
    if estimated_take_home_monthly_income < 0:
        raise ValueError("Estimated income cannot be negative")
    if monthly_living_expenses < 0:
        raise ValueError("Living expenses cannot be negative")
    if employment_delay_months < 0:
        raise ValueError("Employment delay cannot be negative")

    warnings = []
    assumptions = [
        f"Education cost: {quantize_money(education_cost, currency)} {currency}",
        f"Loan amount: {quantize_money(loan_amount, currency)} {currency}",
        f"Annual interest rate: {annual_interest_rate * Decimal('100'):.4f}%",
        f"Repayment tenure: {tenure_months} months",
        f"Estimated monthly take-home income: {quantize_money(estimated_take_home_monthly_income, currency)} {currency}",
        f"Monthly living expenses: {quantize_money(monthly_living_expenses, currency)} {currency}",
        f"Employment delay after graduation: {employment_delay_months} months",
        f"Study duration: {study_duration_months} months",
        "Income and expenses assumed constant unless growth rates specified",
    ]

    if income_growth_rate > 0:
        assumptions.append(f"Annual income growth: {income_growth_rate * Decimal('100'):.2f}%")
    if expense_inflation_rate > 0:
        assumptions.append(f"Annual living expense inflation: {expense_inflation_rate * Decimal('100'):.2f}%")

    if estimated_take_home_monthly_income == 0:
        warnings.append("No take-home income provided - ROI calculation limited")

    from app.financial_engine.emi import calculate_emi
    emi_result = calculate_emi(loan_amount, annual_interest_rate, tenure_months, currency)
    monthly_emi = emi_result.emi
    total_repayment = emi_result.total_repayment
    total_interest = emi_result.total_interest

    assumptions.extend(emi_result.assumptions)

    monthly_surplus = estimated_take_home_monthly_income - monthly_living_expenses - monthly_emi

    cash_flow = []
    cumulative = Decimal("0")
    break_even = None

    total_months = study_duration_months + employment_delay_months + tenure_months + 12

    for month in range(1, total_months + 1):
        if month <= study_duration_months:
            period_label = f"Study Month {month}"
            income = Decimal("0")
            living = Decimal("0")
            emi = Decimal("0")
        elif month <= study_duration_months + employment_delay_months:
            period_label = f"Job Search Month {month - study_duration_months}"
            income = Decimal("0")
            living = monthly_living_expenses
            emi = monthly_emi
        else:
            repayment_month = month - study_duration_months - employment_delay_months
            period_label = f"Repayment Month {repayment_month}"
            income = estimated_take_home_monthly_income
            living = monthly_living_expenses
            emi = monthly_emi if repayment_month <= tenure_months else Decimal("0")

            if income_growth_rate > 0 and repayment_month > 12:
                years = (repayment_month - 1) // 12
                income = income * (Decimal("1") + income_growth_rate) ** years

            if expense_inflation_rate > 0 and repayment_month > 12:
                years = (repayment_month - 1) // 12
                living = living * (Decimal("1") + expense_inflation_rate) ** years

        net = safe_subtract(safe_subtract(income, living), emi)
        cumulative = safe_add(cumulative, net)

        if break_even is None and cumulative >= 0 and month > study_duration_months + employment_delay_months:
            break_even = month - study_duration_months - employment_delay_months

        cash_flow.append(
            CashFlowEntry(
                period=month,
                period_label=period_label,
                income=quantize_money(income, currency),
                living_expenses=quantize_money(living, currency),
                loan_emi=quantize_money(emi, currency),
                net_cash_flow=quantize_money(net, currency),
                cumulative_cash_flow=quantize_money(cumulative, currency),
            )
        )

    return ROIResult(
        monthly_emi=monthly_emi,
        estimated_monthly_surplus=quantize_money(monthly_surplus, currency),
        total_repayment=total_repayment,
        total_interest=total_interest,
        cash_flow_projection=cash_flow,
        break_even_month=break_even,
        assumptions=assumptions,
        warnings=warnings,
        calculation_version="1.0.0",
    )
