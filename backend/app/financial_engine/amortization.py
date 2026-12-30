from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from dateutil.relativedelta import relativedelta

from app.financial_engine.emi import calculate_emi
from app.financial_engine.money import (
    quantize_money,
    safe_add,
    safe_multiply,
    safe_subtract,
    to_decimal,
)


@dataclass(frozen=True)
class AmortizationEntry:
    period: int
    payment_date: date
    opening_balance: Decimal
    interest_component: Decimal
    principal_component: Decimal
    emi: Decimal
    closing_balance: Decimal


@dataclass(frozen=True)
class AmortizationSchedule:
    entries: list[AmortizationEntry]
    total_principal: Decimal
    total_interest: Decimal
    total_payments: Decimal
    final_balance: Decimal
    currency: str


def generate_amortization_schedule(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
    start_date: date,
    currency: str = "INR",
) -> AmortizationSchedule:
    if tenure_months <= 0:
        raise ValueError("Tenure must be positive")
    if principal < 0:
        raise ValueError("Principal cannot be negative")

    emi_result = calculate_emi(principal, annual_interest_rate, tenure_months, currency)
    emi = emi_result.emi
    monthly_rate = to_decimal(annual_interest_rate) / Decimal("12")

    entries = []
    balance = to_decimal(principal)

    for period in range(1, tenure_months + 1):
        payment_date = start_date + relativedelta(months=period - 1)
        opening_balance = balance

        if period == tenure_months:
            interest_component = quantize_money(safe_multiply(opening_balance, monthly_rate), currency)
            principal_component = opening_balance
            actual_emi = safe_add(interest_component, principal_component)
            closing_balance = Decimal("0")
        else:
            interest_component = quantize_money(safe_multiply(opening_balance, monthly_rate), currency)
            principal_component = quantize_money(emi - interest_component, currency)
            if principal_component < 0:
                principal_component = Decimal("0")
                interest_component = emi
            closing_balance = safe_subtract(opening_balance, principal_component)
            if closing_balance < Decimal("0.01"):
                closing_balance = Decimal("0")
            actual_emi = emi

        entries.append(
            AmortizationEntry(
                period=period,
                payment_date=payment_date,
                opening_balance=quantize_money(opening_balance, currency),
                interest_component=interest_component,
                principal_component=principal_component,
                emi=quantize_money(actual_emi, currency),
                closing_balance=quantize_money(closing_balance, currency),
            )
        )
        balance = closing_balance

    total_principal = Decimal("0")
    total_interest = Decimal("0")
    total_payments = Decimal("0")

    for entry in entries:
        total_principal = total_principal + entry.principal_component
        total_interest = total_interest + entry.interest_component
        total_payments = total_payments + entry.emi

    return AmortizationSchedule(
        entries=entries,
        total_principal=quantize_money(total_principal, currency),
        total_interest=quantize_money(total_interest, currency),
        total_payments=quantize_money(total_payments, currency),
        final_balance=quantize_money(entries[-1].closing_balance, currency) if entries else Decimal("0"),
        currency=currency,
    )


def validate_schedule(schedule: AmortizationSchedule) -> list[str]:
    errors = []
    if schedule.final_balance > Decimal("0.01"):
        errors.append(f"Final balance not zero: {schedule.final_balance}")
    if abs(schedule.total_principal - schedule.entries[0].opening_balance) > Decimal("0.01"):
        errors.append("Total principal repaid does not match initial principal")
    if schedule.total_interest < 0:
        errors.append("Total interest is negative")
    for _i, entry in enumerate(schedule.entries):
        if entry.closing_balance < 0:
            errors.append(f"Negative balance at period {entry.period}: {entry.closing_balance}")
        if entry.interest_component < 0:
            errors.append(f"Negative interest at period {entry.period}: {entry.interest_component}")
    return errors
