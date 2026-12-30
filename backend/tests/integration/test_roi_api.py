from decimal import Decimal

import pytest
from httpx import AsyncClient


class TestROIAPI:
    @pytest.mark.asyncio
    async def test_roi_calculation(self, async_client: AsyncClient):
        request = {
            "education_cost": "5000000.0000",
            "loan_amount": "4000000.0000",
            "annual_interest_rate": "10.000000",
            "tenure_months": 120,
            "estimated_take_home_monthly_income": "100000.0000",
            "monthly_living_expenses": "30000.0000",
            "employment_delay_months": 3,
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/roi", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "calculation_id" in data
        assert "monthly_emi" in data
        assert "estimated_monthly_surplus" in data
        assert "cash_flow_projection" in data
        assert len(data["cash_flow_projection"]) > 0

    @pytest.mark.asyncio
    async def test_roi_negative_surplus(self, async_client: AsyncClient):
        request = {
            "education_cost": "6000000.0000",
            "loan_amount": "5500000.0000",
            "annual_interest_rate": "12.000000",
            "tenure_months": 120,
            "estimated_take_home_monthly_income": "80000.0000",
            "monthly_living_expenses": "40000.0000",
            "employment_delay_months": 6,
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/roi", json=request)
        assert response.status_code == 200
        data = response.json()
        assert Decimal(data["estimated_monthly_surplus"]) < 0

    @pytest.mark.asyncio
    async def test_invalid_inputs(self, async_client: AsyncClient):
        request = {
            "education_cost": "5000000.0000",
            "loan_amount": "4000000.0000",
            "annual_interest_rate": "10.000000",
            "tenure_months": 0,
            "estimated_take_home_monthly_income": "100000.0000",
            "monthly_living_expenses": "30000.0000",
            "employment_delay_months": 3,
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/roi", json=request)
        assert response.status_code == 422
