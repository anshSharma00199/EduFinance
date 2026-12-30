from dataclasses import dataclass
from decimal import Decimal, getcontext

from app.financial_engine.money import (
    quantize_money,
    round_emi,
    to_decimal,
)

getcontext().prec = 50


@dataclass(frozen=True)
class EMIResult:
    emi: Decimal
    total_interest: Decimal
    total_repayment: Decimal
    principal: Decimal
    annual_interest_rate: Decimal
    tenure_months: int
    currency: str
    assumptions: list[str]
    calculation_version: str = "1.0.0"


def calculate_emi(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
    currency: str = "INR",
) -> EMIResult:
    if tenure_months <= 0:
        raise ValueError("Tenure must be positive")
    if principal < 0:
        raise ValueError("Principal cannot be negative")

    p = to_decimal(principal)
    r_annual = to_decimal(annual_interest_rate)
    n = tenure_months

    assumptions = [
        f"Principal: {quantize_money(p, currency)} {currency}",
        f"Annual interest rate: {r_annual * Decimal('100'):.6f}%",
        f"Tenure: {n} months",
        "Calculation method: Reducing balance",
    ]

    if r_annual == 0:
        emi = p / Decimal(str(n))
        total_interest = Decimal("0")
        total_repayment = p
        assumptions.append("Zero interest loan - equal principal payments")
    else:
        r_monthly = r_annual / Decimal("12")
        one_plus_r = Decimal("1") + r_monthly
        one_plus_r_n = one_plus_r ** n
        emi = p * r_monthly * one_plus_r_n / (one_plus_r_n - Decimal("1"))
        total_repayment = emi * Decimal(str(n))
        total_interest = total_repayment - p
        assumptions.append(f"Monthly interest rate: {r_monthly * Decimal('100'):.6f}%")

    return EMIResult(
        emi=round_emi(emi, currency),
        total_interest=round_emi(total_interest, currency),
        total_repayment=round_emi(total_repayment, currency),
        principal=quantize_money(p, currency),
        annual_interest_rate=quantize_money(r_annual, currency),
        tenure_months=n,
        currency=currency,
        assumptions=assumptions,
    )


def calculate_emi_from_monthly_rate(
    principal: Decimal,
    monthly_rate: Decimal,
    tenure_months: int,
    currency: str = "INR",
) -> EMIResult:
    if tenure_months <= 0:
        raise ValueError("Tenure must be positive")
    if principal < 0:
        raise ValueError("Principal cannot be negative")

    p = to_decimal(principal)
    r = to_decimal(monthly_rate)
    n = tenure_months

    if r == 0:
        emi = p / Decimal(str(n))
        total_interest = Decimal("0")
    else:
        one_plus_r = Decimal("1") + r
        one_plus_r_n = one_plus_r ** n
        emi = p * r * one_plus_r_n / (one_plus_r_n - Decimal("1"))
        total_repayment = emi * Decimal(str(n))
        total_interest = total_repayment - p

    return EMIResult(
        emi=round_emi(emi, currency),
        total_interest=round_emi(total_interest, currency),
        total_repayment=round_emi(total_repayment, currency),
        principal=quantize_money(p, currency),
        annual_interest_rate=quantize_money(r * Decimal("12"), currency),
        tenure_months=n,
        currency=currency,
        assumptions=[f"Monthly interest rate: {r * Decimal('100'):.6f}%"],
    )
