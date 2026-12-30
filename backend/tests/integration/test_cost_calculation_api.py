from decimal import Decimal

import pytest
from httpx import AsyncClient


class TestCostCalculationAPI:
    @pytest.fixture
    async def valid_calculation_request(self, async_client: AsyncClient):
        # Get a course to use
        uni_resp = await async_client.get("/api/v1/universities")
        university = uni_resp.json()["items"][0]
        detail_resp = await async_client.get(f"/api/v1/universities/{university['id']}")
        course = detail_resp.json()["courses"][0]

        return {
            "course_id": course["id"],
            "duration_months": 24,
            "tuition_growth_rate": "0.050000",
            "living_cost_growth_rate": "0.040000",
            "accommodation_type": "shared",
            "display_currency": "INR",
            "exchange_rate": "83.0000000000",
            "exchange_rate_date": "2024-01-01",
            "include_emergency_reserve": True,
            "emergency_reserve_percent": "0.050000",
        }

    @pytest.mark.asyncio
    async def test_education_cost_calculation(self, async_client: AsyncClient, valid_calculation_request):
        response = await async_client.post("/api/v1/calculations/education-cost", json=valid_calculation_request)
        assert response.status_code == 200
        data = response.json()
        assert "calculation_id" in data
        assert "total_cost" in data
        assert "cost_breakdown" in data
        assert "exchange_rate" in data
        assert data["currency"] == "INR"
        assert Decimal(data["total_cost"]) > 0

    @pytest.mark.asyncio
    async def test_invalid_course_id(self, async_client: AsyncClient, valid_calculation_request):
        invalid_request = valid_calculation_request.copy()
        invalid_request["course_id"] = "00000000-0000-0000-0000-000000000000"
        response = await async_client.post("/api/v1/calculations/education-cost", json=invalid_request)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_invalid_growth_rate(self, async_client: AsyncClient, valid_calculation_request):
        invalid_request = valid_calculation_request.copy()
        invalid_request["tuition_growth_rate"] = "-0.05"
        response = await async_client.post("/api/v1/calculations/education-cost", json=invalid_request)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_invalid_duration(self, async_client: AsyncClient, valid_calculation_request):
        invalid_request = valid_calculation_request.copy()
        invalid_request["duration_months"] = 0
        response = await async_client.post("/api/v1/calculations/education-cost", json=invalid_request)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_missing_required_fields(self, async_client: AsyncClient):
        response = await async_client.post("/api/v1/calculations/education-cost", json={})
        assert response.status_code == 422
