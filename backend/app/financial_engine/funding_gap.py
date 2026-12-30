from dataclasses import dataclass
from decimal import Decimal

from app.financial_engine.money import (
    quantize_money,
    to_decimal,
)


@dataclass(frozen=True)
class FundingGapResult:
    total_cost: Decimal
    confirmed_funding: Decimal
    funding_gap: Decimal
    surplus: Decimal
    currency: str
    breakdown: dict


def calculate_funding_gap(
    total_cost: Decimal,
    savings: Decimal,
    family_contribution: Decimal,
    confirmed_scholarships: Decimal,
    currency: str = "INR",
) -> FundingGapResult:
    cost = to_decimal(total_cost)
    savings_amt = to_decimal(savings)
    family_amt = to_decimal(family_contribution)
    scholarship_amt = to_decimal(confirmed_scholarships)

    if cost < 0:
        raise ValueError("Total cost cannot be negative")
    if savings_amt < 0:
        raise ValueError("Savings cannot be negative")
    if family_amt < 0:
        raise ValueError("Family contribution cannot be negative")
    if scholarship_amt < 0:
        raise ValueError("Confirmed scholarships cannot be negative")

    confirmed_funding = savings_amt + family_amt + scholarship_amt

    if confirmed_funding >= cost:
        funding_gap = Decimal("0")
        surplus = confirmed_funding - cost
    else:
        funding_gap = cost - confirmed_funding
        surplus = Decimal("0")

    return FundingGapResult(
        total_cost=quantize_money(cost, currency),
        confirmed_funding=quantize_money(confirmed_funding, currency),
        funding_gap=quantize_money(funding_gap, currency),
        surplus=quantize_money(surplus, currency),
        currency=currency,
        breakdown={
            "savings": quantize_money(savings_amt, currency),
            "family_contribution": quantize_money(family_amt, currency),
            "confirmed_scholarships": quantize_money(scholarship_amt, currency),
        },
    )
