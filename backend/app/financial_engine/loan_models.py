from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum


class InterestType(StrEnum):
    FIXED = "fixed"
    FLOATING = "floating"
    HYBRID = "hybrid"


class InterestAccrualMethod(StrEnum):
    SIMPLE = "simple"
    MONTHLY_COMPOUNDING = "monthly_compounding"
    DAILY_COMPOUNDING = "daily_compounding"


class CapitalizationMethod(StrEnum):
    NONE = "none"
    AT_MORATORIUM_END = "at_moratorium_end"
    QUARTERLY = "quarterly"
    MONTHLY = "monthly"


@dataclass(frozen=True)
class Disbursement:
    amount: Decimal
    currency: str
    disbursement_date: date
    interest_start_date: date
    applicable_rate: Decimal


@dataclass(frozen=True)
class LoanTerms:
    principal: Decimal
    annual_interest_rate: Decimal
    interest_type: InterestType
    fixed_or_floating: str
    processing_fee: Decimal
    collateral_requirement: str | None
    moratorium_months: int
    repayment_tenure_months: int
    interest_accrual_method: InterestAccrualMethod
    capitalization_method: CapitalizationMethod
    disbursements: list[Disbursement]
    currency: str

    def __post_init__(self) -> None:
        if self.repayment_tenure_months <= 0:
            raise ValueError("Repayment tenure must be positive")
        if self.moratorium_months < 0:
            raise ValueError("Moratorium months cannot be negative")
        if self.processing_fee < 0:
            raise ValueError("Processing fee cannot be negative")


@dataclass(frozen=True)
class LoanProductInfo:
    lender_name: str
    product_name: str
    currency: str
    min_loan_amount: Decimal
    max_loan_amount: Decimal
    interest_rate_min: Decimal
    interest_rate_max: Decimal
    interest_type: InterestType
    fixed_or_floating: str
    processing_fee: Decimal
    collateral_requirement: str | None
    moratorium_months: int
    repayment_tenure_months: int
    interest_accrual_method: InterestAccrualMethod
    capitalization_method: CapitalizationMethod
    verification_status: str
    source_url: str | None
    effective_from: date
    effective_until: date | None
