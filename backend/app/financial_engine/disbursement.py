from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from dateutil.relativedelta import relativedelta

from app.financial_engine.constants import DAYS_PER_YEAR_365
from app.financial_engine.loan_models import Disbursement
from app.financial_engine.money import (
    quantize_money,
    safe_add,
    safe_multiply,
)


@dataclass(frozen=True)
class DisbursementSchedule:
    disbursements: list[Disbursement]
    total_disbursed: Decimal
    currency: str


def create_disbursement_schedule(
    total_principal: Decimal,
    disbursement_count: int,
    first_disbursement_date: date,
    interval_months: int,
    currency: str,
    annual_rate: Decimal,
) -> DisbursementSchedule:
    if disbursement_count <= 0:
        raise ValueError("Disbursement count must be positive")
    if total_principal <= 0:
        raise ValueError("Total principal must be positive")
    if interval_months <= 0:
        raise ValueError("Interval months must be positive")

    per_disbursement = quantize_money(total_principal / Decimal(str(disbursement_count)), currency)
    disbursements = []

    for i in range(disbursement_count):
        disb_date = first_disbursement_date + relativedelta(months=interval_months * i)
        disbursements.append(
            Disbursement(
                amount=per_disbursement if i+1 < disbursement_count else total_principal - i*per_disbursement,
                currency=currency,
                disbursement_date=disb_date,
                interest_start_date=disb_date,
                applicable_rate=annual_rate,
            )
        )

    return DisbursementSchedule(
        disbursements=disbursements,
        total_disbursed=quantize_money(total_principal, currency),
        currency=currency,
    )


def create_custom_disbursement_schedule(
    disbursements: list[Disbursement],
    currency: str,
) -> DisbursementSchedule:
    total = Decimal("0")
    for d in disbursements:
        total = safe_add(total, d.amount)
    return DisbursementSchedule(
        disbursements=disbursements,
        total_disbursed=quantize_money(total, currency),
        currency=currency,
    )


def calculate_interest_during_moratorium(
    disbursements: list[Disbursement],
    moratorium_end_date: date,
    day_count: int = DAYS_PER_YEAR_365,
) -> Decimal:
    total_interest = Decimal("0")
    for disb in disbursements:
        if disb.interest_start_date >= moratorium_end_date:
            continue
        days = (moratorium_end_date - disb.interest_start_date).days
        if days <= 0:
            continue
        interest = safe_multiply(
            safe_multiply(disb.amount, disb.applicable_rate),
            Decimal(str(days)) / Decimal(str(day_count))
        )
        total_interest = safe_add(total_interest, interest)
    return quantize_money(total_interest, disbursements[0].currency if disbursements else "USD")
