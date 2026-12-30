from decimal import Decimal

import pytest

from app.financial_engine.currency import ExchangeRate
from app.financial_engine.scenarios import (
    ScenarioAdjustments,
    ScenarioSimulationResult,
    simulate_financial_scenario,
)


class TestSimulateFinancialScenario:
    @pytest.fixture
    def base_inputs(self):
        fx = ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.00"),
            provider="test",
            observed_at="2024-01-01",
        )
        return {
            "base_tuition": Decimal("50000"),
            "duration_months": 24,
            "tuition_growth_rate": Decimal("0.05"),
            "living_cost_growth_rate": Decimal("0.04"),
            "monthly_living_cost": Decimal("1500"),
            "accommodation_type": "shared",
            "display_currency": "INR",
            "exchange_rate": fx,
            "include_emergency_reserve": True,
            "emergency_reserve_percent": Decimal("0.05"),
            "insurance_annual": Decimal("1000"),
            "travel_one_time": Decimal("100000"),
            "visa_fees_one_time": Decimal("15000"),
            "books_supplies_annual": Decimal("500"),
            "one_time_fees": Decimal("0"),
            "savings": Decimal("1000000"),
            "family_contribution": Decimal("500000"),
            "confirmed_scholarships": Decimal("200000"),
            "annual_interest_rate": Decimal("0.10"),
            "tenure_months": 120,
            "estimated_take_home_monthly_income": Decimal("100000"),
            "monthly_living_expenses": Decimal("30000"),
            "employment_delay_months": 3,
        }

    @pytest.fixture
    def scenario_adjustments(self):
        return {
            "optimistic": ScenarioAdjustments(
                tuition_growth_adjustment=Decimal("-0.02"),
                living_cost_adjustment=Decimal("-0.01"),
                salary_adjustment=Decimal("0.15"),
                employment_delay_months=-3,
                fx_rate_adjustment=Decimal("-0.05"),
                interest_rate_adjustment=Decimal("-0.01"),
            ),
            "expected": ScenarioAdjustments(
                tuition_growth_adjustment=Decimal("0"),
                living_cost_adjustment=Decimal("0"),
                salary_adjustment=Decimal("0"),
                employment_delay_months=0,
                fx_rate_adjustment=Decimal("0"),
                interest_rate_adjustment=Decimal("0"),
            ),
            "stress": ScenarioAdjustments(
                tuition_growth_adjustment=Decimal("0.05"),
                living_cost_adjustment=Decimal("0.04"),
                salary_adjustment=Decimal("-0.20"),
                employment_delay_months=6,
                fx_rate_adjustment=Decimal("0.10"),
                interest_rate_adjustment=Decimal("0.02"),
            ),
        }

    def test_simulation_runs(self, base_inputs, scenario_adjustments):
        result = simulate_financial_scenario(base_inputs, scenario_adjustments)
        assert isinstance(result, ScenarioSimulationResult)
        assert "optimistic" in result.scenarios
        assert "expected" in result.scenarios
        assert "stress" in result.scenarios

    def test_optimistic_better_than_stress(self, base_inputs, scenario_adjustments):
        result = simulate_financial_scenario(base_inputs, scenario_adjustments)
        opt = result.scenarios["optimistic"]
        stress = result.scenarios["stress"]
        assert opt.total_cost < stress.total_cost
        assert opt.monthly_emi <= stress.monthly_emi
        assert opt.monthly_surplus >= stress.monthly_surplus

    def test_comparison_ranges(self, base_inputs, scenario_adjustments):
        result = simulate_financial_scenario(base_inputs, scenario_adjustments)
        comp = result.comparison
        assert comp.cost_range["min"] <= comp.cost_range["max"]
        assert comp.emi_range["min"] <= comp.emi_range["max"]
        assert comp.surplus_range["min"] <= comp.surplus_range["max"]

    def test_calculation_version(self, base_inputs, scenario_adjustments):
        result = simulate_financial_scenario(base_inputs, scenario_adjustments)
        assert result.calculation_version == "1.0.0"
