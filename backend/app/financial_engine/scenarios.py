from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.financial_engine.cost_calculator import calculate_education_cost
from app.financial_engine.currency import ExchangeRate
from app.financial_engine.funding_gap import calculate_funding_gap
from app.financial_engine.money import to_decimal
from app.financial_engine.roi import calculate_roi


@dataclass(frozen=True)
class ScenarioAdjustments:
    tuition_growth_adjustment: Decimal
    living_cost_adjustment: Decimal
    salary_adjustment: Decimal
    employment_delay_months: int
    fx_rate_adjustment: Decimal
    interest_rate_adjustment: Decimal


@dataclass(frozen=True)
class ScenarioResult:
    scenario_name: str
    total_cost: Decimal
    funding_gap: Decimal
    monthly_emi: Decimal
    total_repayment: Decimal
    monthly_surplus: Decimal
    break_even_month: int | None
    assumptions: list[str]
    warnings: list[str]


@dataclass(frozen=True)
class ScenarioComparison:
    cost_range: dict[str, Decimal]
    emi_range: dict[str, Decimal]
    surplus_range: dict[str, Decimal]


@dataclass(frozen=True)
class ScenarioSimulationResult:
    scenarios: dict[str, ScenarioResult]
    comparison: ScenarioComparison
    calculation_version: str


def apply_adjustments(
    base_value: Decimal,
    adjustment: Decimal,
    is_percentage: bool = False,
) -> Decimal:
    if is_percentage:
        return base_value * (Decimal("1") + adjustment)
    return base_value + adjustment


def simulate_financial_scenario(
    base_inputs: dict[str, Any],
    scenario_adjustments: dict[str, ScenarioAdjustments],
) -> ScenarioSimulationResult:
    results = {}

    for scenario_name, adjustments in scenario_adjustments.items():
        tuition_growth = apply_adjustments(
            to_decimal(base_inputs["tuition_growth_rate"]),
            adjustments.tuition_growth_adjustment,
            is_percentage=True,
        )
        living_growth = apply_adjustments(
            to_decimal(base_inputs["living_cost_growth_rate"]),
            adjustments.living_cost_adjustment,
            is_percentage=True,
        )
        salary = apply_adjustments(
            to_decimal(base_inputs["estimated_take_home_monthly_income"]),
            adjustments.salary_adjustment,
            is_percentage=True,
        )
        employment_delay = base_inputs["employment_delay_months"] + adjustments.employment_delay_months
        fx_rate = apply_adjustments(
            base_inputs["exchange_rate"].rate,
            adjustments.fx_rate_adjustment,
            is_percentage=True,
        )
        interest_rate = apply_adjustments(
            to_decimal(base_inputs["annual_interest_rate"]),
            adjustments.interest_rate_adjustment,
            is_percentage=True,
        )

        if base_inputs["exchange_rate"].base_currency == base_inputs["display_currency"]:
            fx_rate = Decimal(1)
        adjusted_fx = ExchangeRate(
            base_currency=base_inputs["exchange_rate"].base_currency,
            quote_currency=base_inputs["exchange_rate"].quote_currency,
            rate=fx_rate,
            provider=base_inputs["exchange_rate"].provider + f" ({scenario_name} adjusted)",
            observed_at=base_inputs["exchange_rate"].observed_at,
        )

        cost_result = calculate_education_cost(
            base_tuition=to_decimal(base_inputs["base_tuition"]),
            duration_months=base_inputs["duration_months"],
            annual_tuition_growth=tuition_growth,
            annual_living_cost_growth=living_growth,
            monthly_living_cost=to_decimal(base_inputs["monthly_living_cost"]),
            accommodation_type=base_inputs["accommodation_type"],
            display_currency=base_inputs["display_currency"],
            exchange_rate=adjusted_fx,
            include_emergency_reserve=base_inputs.get("include_emergency_reserve", True),
            emergency_reserve_percent=to_decimal(base_inputs.get("emergency_reserve_percent", "0.05")),
            insurance_annual=to_decimal(base_inputs.get("insurance_annual", "0")),
            travel_one_time=to_decimal(base_inputs.get("travel_one_time", "0")),
            visa_fees_one_time=to_decimal(base_inputs.get("visa_fees_one_time", "0")),
            books_supplies_annual=to_decimal(base_inputs.get("books_supplies_annual", "0")),
            one_time_fees=to_decimal(base_inputs.get("one_time_fees", "0")),
        )

        funding_result = calculate_funding_gap(
            total_cost=cost_result.total_cost,
            savings=to_decimal(base_inputs["savings"]),
            family_contribution=to_decimal(base_inputs["family_contribution"]),
            confirmed_scholarships=to_decimal(base_inputs["confirmed_scholarships"]),
            currency=base_inputs["display_currency"],
        )

        loan_amount = funding_result.funding_gap
        if base_inputs.get("manual_loan_amount"):
            loan_amount = to_decimal(base_inputs["manual_loan_amount"])

        roi_result = calculate_roi(
            education_cost=cost_result.total_cost,
            loan_amount=loan_amount,
            annual_interest_rate=interest_rate,
            tenure_months=base_inputs["tenure_months"],
            estimated_take_home_monthly_income=salary,
            monthly_living_expenses=to_decimal(base_inputs["monthly_living_expenses"]),
            employment_delay_months=max(0, employment_delay),
            currency=base_inputs["display_currency"],
            study_duration_months=base_inputs["duration_months"],
            moratorium_months=base_inputs.get("moratorium_months",0),
            interest_during_moratorium=base_inputs.get("interest_during_moratorium","capitalized"),
        )

        results[scenario_name] = ScenarioResult(
            scenario_name=scenario_name,
            total_cost=cost_result.total_cost,
            funding_gap=funding_result.funding_gap,
            monthly_emi=roi_result.monthly_emi,
            total_repayment=roi_result.total_repayment,
            monthly_surplus=roi_result.estimated_monthly_surplus,
            break_even_month=roi_result.break_even_month,
            assumptions=cost_result.assumptions + funding_result.assumptions if hasattr(funding_result, 'assumptions') else cost_result.assumptions,
            warnings=cost_result.warnings + roi_result.warnings,
        )

    cost_values = [r.total_cost for r in results.values()]
    emi_values = [r.monthly_emi for r in results.values()]
    surplus_values = [r.monthly_surplus for r in results.values()]

    comparison = ScenarioComparison(
        cost_range={"min": min(cost_values), "max": max(cost_values)},
        emi_range={"min": min(emi_values), "max": max(emi_values)},
        surplus_range={"min": min(surplus_values), "max": max(surplus_values)},
    )

    return ScenarioSimulationResult(
        scenarios=results,
        comparison=comparison,
        calculation_version="1.0.0",
    )
