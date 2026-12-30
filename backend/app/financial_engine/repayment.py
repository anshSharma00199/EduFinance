"""One repayment policy for the loan, ROI and scenario endpoints."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from dateutil.relativedelta import relativedelta

from app.financial_engine.amortization import AmortizationSchedule, generate_amortization_schedule
from app.financial_engine.money import quantize_money


@dataclass(frozen=True)
class Repayment:
    schedule: AmortizationSchedule
    accrued: Decimal
    paid_separately: Decimal
    assumptions: list[str]

    @property
    def total(self) -> Decimal:
        return self.schedule.total_payments + self.paid_separately


def repayment(
    principal: Decimal,
    rate: Decimal,
    tenure: int,
    currency: str,
    months: int = 0,
    treatment: str = "capitalized",
    draws: list[tuple[date, Decimal]] | None = None,
) -> Repayment:
    draws = sorted(draws or [(date.today(), principal)])
    start = draws[0][0]
    end = start + relativedelta(months=months)
    if sum(amount for _, amount in draws) != principal or draws[-1][0] > end:
        raise ValueError("Disbursements must total principal and precede repayment")
    # Whole calendar months at nominal annual rate / 12. Prorate a partial
    # month over the actual length of that draw's next monthly interval.
    interest = Decimal(0)
    for when, amount in draws:
        delta = relativedelta(end, when)
        whole = delta.years * 12 + delta.months
        anchor = when + relativedelta(months=whole)
        following = when + relativedelta(months=whole + 1)
        elapsed = whole + Decimal((end - anchor).days) / (following - anchor).days
        interest += amount * rate * elapsed / 12
    accrued = quantize_money(interest, currency)
    capitalized = accrued if treatment == "capitalized" else Decimal(0)
    schedule = generate_amortization_schedule(
        principal + capitalized, rate, tenure, end + relativedelta(months=1), currency
    )
    return Repayment(
        schedule,
        accrued,
        accrued - capitalized,
        [
            f"Annual rate {rate * 100}% on a reducing balance over {tenure} payments",
            f"{months} months of simple moratorium interest ({treatment}): {accrued} {currency}",
            "Separate interest is included in total repayment. Fees are excluded.",
        ],
    )
