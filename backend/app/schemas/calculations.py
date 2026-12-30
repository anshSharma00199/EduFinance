from datetime import date
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CostBreakdownItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category: str
    original_amount: Decimal
    original_currency: str
    converted_amount: Decimal
    display_currency: str
    frequency: str
    study_period: str
    projected_amount: Decimal
    exchange_rate: Decimal
    exchange_rate_date: str
    source_reference: str | None = None
    is_estimated: bool


class ExchangeRateInfo(BaseModel):
    base_currency: str
    quote_currency: str
    rate: Decimal
    observed_at: str


class EducationCostRequest(BaseModel):
    annual_tuition: Decimal | None = Field(default=None, gt=0, le=100000000, decimal_places=2)
    monthly_living_cost: Decimal | None = Field(default=None, gt=0, le=10000000, decimal_places=2)
    course_id: UUID
    duration_months: int = Field(ge=1, le=120)
    tuition_growth_rate: Decimal = Field(ge=0, le=1, decimal_places=6)
    living_cost_growth_rate: Decimal = Field(ge=0, le=1, decimal_places=6)
    accommodation_type: str = Field(pattern="^[a-zA-Z_ -]{1,50}$")
    display_currency: str = Field(pattern="^[A-Z]{3}$")
    exchange_rate: Decimal = Field(gt=0, le=1000000, decimal_places=10)
    exchange_rate_date: date
    include_emergency_reserve: bool = True
    emergency_reserve_percent: Decimal = Field(
        default=Decimal("0.05"), ge=0, le=1, decimal_places=6
    )


class EducationCostResponse(BaseModel):
    request_inputs: EducationCostRequest
    course_id: UUID
    duration_months: int
    base_tuition: Decimal
    monthly_living_cost: Decimal
    calculation_id: UUID
    currency: str
    destination_currency: str
    total_cost: Decimal
    cost_breakdown: list[CostBreakdownItem]
    exchange_rate: ExchangeRateInfo
    assumptions: list[str]
    sources: list[dict]
    warnings: list[str]
    calculation_version: str


class FundingGapRequest(BaseModel):
    total_cost: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    savings: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    family_contribution: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    confirmed_scholarship: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    currency: str = Field(pattern="^[A-Z]{3}$")


class FundingGapResponse(BaseModel):
    breakdown: dict[str, Decimal]
    total_cost: Decimal
    confirmed_funding: Decimal
    funding_gap: Decimal
    surplus: Decimal
    currency: str


class Draw(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=16, decimal_places=2)
    draw_date: date = Field(alias="date", le=date(9900, 1, 1))


class GraceTerms(BaseModel):
    moratorium_months: int = Field(default=0, ge=0, le=60)
    interest_during_moratorium: Literal["capitalized", "simple", "paid"] = "capitalized"


class LoanCalculationRequest(GraceTerms):
    principal: Decimal = Field(gt=0, max_digits=16, decimal_places=2)
    annual_interest_rate: Decimal = Field(ge=0, le=100, decimal_places=6)
    tenure_months: int = Field(ge=1, le=360)
    currency: str = Field(pattern="^[A-Z]{3}$")
    disbursement_schedule: list[Draw] | None = Field(None, min_length=1, max_length=120)


class AmortizationEntry(BaseModel):
    period: int
    payment_date: date
    opening_balance: Decimal
    interest_component: Decimal
    principal_component: Decimal
    emi: Decimal
    closing_balance: Decimal


class LoanCalculationResponse(BaseModel):
    request_inputs: LoanCalculationRequest
    moratorium_interest: Decimal
    calculation_id: UUID
    principal: Decimal
    annual_interest_rate: Decimal
    tenure_months: int
    monthly_emi: Decimal
    total_interest: Decimal
    total_repayment: Decimal
    currency: str
    amortization_schedule: list[AmortizationEntry]
    assumptions: list[str]
    warnings: list[str]
    calculation_version: str


class ROICalculationRequest(GraceTerms):
    study_duration_months: int = Field(24, ge=1, le=120)
    education_cost: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    loan_amount: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    annual_interest_rate: Decimal = Field(ge=0, le=100, decimal_places=6)
    tenure_months: int = Field(ge=1, le=360)
    estimated_take_home_monthly_income: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    monthly_living_expenses: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    employment_delay_months: int = Field(ge=0, le=60)
    currency: str = Field(pattern="^[A-Z]{3}$")


class CashFlowEntry(BaseModel):
    period: int
    period_label: str
    income: Decimal
    living_expenses: Decimal
    loan_emi: Decimal
    net_cash_flow: Decimal
    cumulative_cash_flow: Decimal


class ROICalculationResponse(BaseModel):
    request_inputs: ROICalculationRequest
    calculation_id: UUID
    monthly_emi: Decimal
    estimated_monthly_surplus: Decimal
    total_repayment: Decimal
    total_interest: Decimal
    cash_flow_projection: list[CashFlowEntry]
    break_even_month: int | None
    assumptions: list[str]
    warnings: list[str]
    calculation_version: str


class ScenarioAdjustments(BaseModel):
    tuition_growth_adjustment: Decimal = Field(gt=-1, le=1, decimal_places=6)
    living_cost_adjustment: Decimal = Field(gt=-1, le=1, decimal_places=6)
    salary_adjustment: Decimal = Field(gt=-1, le=1, decimal_places=6)
    employment_delay_months: int = Field(ge=-60, le=60)
    fx_rate_adjustment: Decimal = Field(gt=-1, le=1, decimal_places=6)
    interest_rate_adjustment: Decimal = Field(gt=-1, le=1, decimal_places=6)


class ScenarioResult(BaseModel):
    scenario_name: str
    total_cost: Decimal
    funding_gap: Decimal
    monthly_emi: Decimal
    total_repayment: Decimal
    monthly_surplus: Decimal
    break_even_month: int | None
    assumptions: list[str]
    warnings: list[str]


class ScenarioComparison(BaseModel):
    cost_range: dict
    emi_range: dict
    surplus_range: dict


class ScenarioInputs(GraceTerms):
    base_tuition: Decimal = Field(ge=0, le=100000000, decimal_places=4)
    base_currency: str = Field("USD", pattern="^[A-Z]{3}$")
    display_currency: str = Field(pattern="^[A-Z]{3}$")
    exchange_rate: Decimal = Field(gt=0, le=1000000, decimal_places=10)
    exchange_rate_date: date
    duration_months: int = Field(ge=1, le=120)
    tuition_growth_rate: Decimal = Field(ge=0, le=1)
    living_cost_growth_rate: Decimal = Field(ge=0, le=1)
    monthly_living_cost: Decimal = Field(ge=0, le=10000000, decimal_places=4)
    accommodation_type: str = Field(pattern="^[a-zA-Z_ -]{1,50}$")
    include_emergency_reserve: bool = True
    emergency_reserve_percent: Decimal = Field(Decimal("0.05"), ge=0, le=1)
    insurance_annual: Decimal = Field(Decimal(0), ge=0, max_digits=18, decimal_places=4)
    travel_one_time: Decimal = Field(Decimal(0), ge=0, max_digits=18, decimal_places=4)
    visa_fees_one_time: Decimal = Field(Decimal(0), ge=0, max_digits=18, decimal_places=4)
    books_supplies_annual: Decimal = Field(Decimal(0), ge=0, max_digits=18, decimal_places=4)
    one_time_fees: Decimal = Field(Decimal(0), ge=0, max_digits=18, decimal_places=4)
    savings: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    family_contribution: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    confirmed_scholarships: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    annual_interest_rate: Decimal = Field(ge=0, le=1)
    tenure_months: int = Field(ge=1, le=360)
    estimated_take_home_monthly_income: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    monthly_living_expenses: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    employment_delay_months: int = Field(ge=0, le=60)
    manual_loan_amount: Decimal | None = Field(None, ge=0, max_digits=18, decimal_places=4)


class ScenarioSimulationRequest(BaseModel):
    base_inputs: ScenarioInputs
    scenario_adjustments: dict[str, ScenarioAdjustments] = Field(min_length=1, max_length=8)


class ScenarioSimulationResponse(BaseModel):
    request_inputs: ScenarioSimulationRequest
    calculation_id: UUID
    scenarios: dict[str, ScenarioResult]
    comparison: ScenarioComparison
    calculation_version: str
