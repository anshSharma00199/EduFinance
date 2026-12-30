
import pytest
from httpx import AsyncClient


class TestFundingGapAPI:
    @pytest.mark.asyncio
    async def test_funding_gap_calculation(self, async_client: AsyncClient):
        request = {
            "total_cost": "5000000.0000",
            "savings": "1000000.0000",
            "family_contribution": "500000.0000",
            "confirmed_scholarship": "200000.0000",
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/funding-gap", json=request)
        assert response.status_code == 200
        data = response.json()
        assert data["total_cost"] == "5000000.0000"
        assert data["confirmed_funding"] == "1700000.0000"
        assert data["funding_gap"] == "3300000.0000"
        assert data["surplus"] == "0.0000"

    @pytest.mark.asyncio
    async def test_surplus_calculation(self, async_client: AsyncClient):
        request = {
            "total_cost": "3000000.0000",
            "savings": "2000000.0000",
            "family_contribution": "1000000.0000",
            "confirmed_scholarship": "500000.0000",
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/funding-gap", json=request)
        assert response.status_code == 200
        data = response.json()
        assert data["funding_gap"] == "0.0000"
        assert data["surplus"] == "500000.0000"

    @pytest.mark.asyncio
    async def test_invalid_negative_values(self, async_client: AsyncClient):
        request = {
            "total_cost": "5000000.0000",
            "savings": "-100000.0000",
            "family_contribution": "500000.0000",
            "confirmed_scholarship": "200000.0000",
            "currency": "INR",
        }
        response = await async_client.post("/api/v1/calculations/funding-gap", json=request)
        assert response.status_code == 422
