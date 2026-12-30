from decimal import Decimal

import pytest
from httpx import AsyncClient


class TestScenariosAPI:
    @pytest.mark.asyncio
    async def test_scenario_simulation(self, async_client: AsyncClient):
        request = {
            "base_inputs": {
                "base_tuition": "50000",
                "duration_months": 24,
                "tuition_growth_rate": "0.050000",
                "living_cost_growth_rate": "0.040000",
                "monthly_living_cost": "1500",
                "accommodation_type": "shared",
                "display_currency": "INR",
                "exchange_rate": "83.0000000000",
                "exchange_rate_date": "2024-01-01",
                "include_emergency_reserve": True,
                "emergency_reserve_percent": "0.050000",
                "insurance_annual": "1000",
                "travel_one_time": "100000",
                "visa_fees_one_time": "15000",
                "books_supplies_annual": "500",
                "one_time_fees": "0",
                "savings": "1000000",
                "family_contribution": "500000",
                "confirmed_scholarships": "200000",
                "annual_interest_rate": "0.100000",
                "tenure_months": 120,
                "estimated_take_home_monthly_income": "100000",
                "monthly_living_expenses": "30000",
                "employment_delay_months": 3,
            },
            "scenario_adjustments": {
                "optimistic": {
                    "tuition_growth_adjustment": "-0.02",
                    "living_cost_adjustment": "-0.01",
                    "salary_adjustment": "0.15",
                    "employment_delay_months": -3,
                    "fx_rate_adjustment": "-0.05",
                    "interest_rate_adjustment": "-0.01",
                },
                "expected": {
                    "tuition_growth_adjustment": "0",
                    "living_cost_adjustment": "0",
                    "salary_adjustment": "0",
                    "employment_delay_months": 0,
                    "fx_rate_adjustment": "0",
                    "interest_rate_adjustment": "0",
                },
                "stress": {
                    "tuition_growth_adjustment": "0.05",
                    "living_cost_adjustment": "0.04",
                    "salary_adjustment": "-0.20",
                    "employment_delay_months": 6,
                    "fx_rate_adjustment": "0.10",
                    "interest_rate_adjustment": "0.02",
                },
            },
        }
        response = await async_client.post("/api/v1/calculations/scenarios", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "scenarios" in data
        assert "optimistic" in data["scenarios"]
        assert "expected" in data["scenarios"]
        assert "stress" in data["scenarios"]
        assert "comparison" in data

    @pytest.mark.asyncio
    async def test_scenario_ordering(self, async_client: AsyncClient):
        request = {
            "base_inputs": {
                "base_tuition": "50000",
                "duration_months": 24,
                "tuition_growth_rate": "0.050000",
                "living_cost_growth_rate": "0.040000",
                "monthly_living_cost": "1500",
                "accommodation_type": "shared",
                "display_currency": "INR",
                "exchange_rate": "83.0000000000",
                "exchange_rate_date": "2024-01-01",
                "include_emergency_reserve": True,
                "emergency_reserve_percent": "0.050000",
                "insurance_annual": "1000",
                "travel_one_time": "100000",
                "visa_fees_one_time": "15000",
                "books_supplies_annual": "500",
                "one_time_fees": "0",
                "savings": "1000000",
                "family_contribution": "500000",
                "confirmed_scholarships": "200000",
                "annual_interest_rate": "0.100000",
                "tenure_months": 120,
                "estimated_take_home_monthly_income": "100000",
                "monthly_living_expenses": "30000",
                "employment_delay_months": 3,
            },
            "scenario_adjustments": {
                "optimistic": {
                    "tuition_growth_adjustment": "-0.02",
                    "living_cost_adjustment": "-0.01",
                    "salary_adjustment": "0.15",
                    "employment_delay_months": -3,
                    "fx_rate_adjustment": "-0.05",
                    "interest_rate_adjustment": "-0.01",
                },
                "expected": {
                    "tuition_growth_adjustment": "0",
                    "living_cost_adjustment": "0",
                    "salary_adjustment": "0",
                    "employment_delay_months": 0,
                    "fx_rate_adjustment": "0",
                    "interest_rate_adjustment": "0",
                },
                "stress": {
                    "tuition_growth_adjustment": "0.05",
                    "living_cost_adjustment": "0.04",
                    "salary_adjustment": "-0.20",
                    "employment_delay_months": 6,
                    "fx_rate_adjustment": "0.10",
                    "interest_rate_adjustment": "0.02",
                },
            },
        }
        response = await async_client.post("/api/v1/calculations/scenarios", json=request)
        data = response.json()
        opt = data["scenarios"]["optimistic"]
        stress = data["scenarios"]["stress"]
        assert Decimal(opt["total_cost"]) < Decimal(stress["total_cost"])
