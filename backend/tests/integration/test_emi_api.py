from decimal import Decimal

import pytest
from httpx import AsyncClient


class TestEMIAPI:
    @pytest.mark.asyncio
    async def test_emi_calculation(self, async_client: AsyncClient):
        request = {
            "principal": "4000000.0000",
            "annual_interest_rate": "10.000000",
            "tenure_months": 120,
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/loan", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "calculation_id" in data
        assert "monthly_emi" in data
        assert "amortization_schedule" in data
        assert len(data["amortization_schedule"]) == 120
        assert Decimal(data["monthly_emi"]) > 0

    @pytest.mark.asyncio
    async def test_emi_zero_interest(self, async_client: AsyncClient):
        request = {
            "principal": "1000000.0000",
            "annual_interest_rate": "0.000000",
            "tenure_months": 60,
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/loan", json=request)
        assert response.status_code == 200
        data = response.json()
        assert Decimal(data["monthly_emi"]) == Decimal("16666.67")

    @pytest.mark.asyncio
    async def test_emi_with_moratorium(self, async_client: AsyncClient):
        request = {
            "principal": "4000000.0000",
            "annual_interest_rate": "10.000000",
            "tenure_months": 120,
            "currency": "INR",
            "moratorium_months": 12,
            "interest_during_moratorium": "capitalized",
        }
        response = await async_client.post("/api/v1/calculations/loan", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "calculation_id" in data

    @pytest.mark.asyncio
    async def test_invalid_principal(self, async_client: AsyncClient):
        request = {
            "principal": "-1000000.0000",
            "annual_interest_rate": "10.000000",
            "tenure_months": 120,
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/loan", json=request)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_invalid_tenure(self, async_client: AsyncClient):
        request = {
            "principal": "4000000.0000",
            "annual_interest_rate": "10.000000",
            "tenure_months": 0,
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/loan", json=request)
        assert response.status_code == 422
