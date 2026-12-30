import pytest
from httpx import AsyncClient


class TestReportsAPI:
    @pytest.mark.asyncio
    async def test_generate_report(self, async_client: AsyncClient):
        # First create a calculation to use for report
        cost_resp = await async_client.post("/api/v1/calculations/education-cost", json={
            "course_id": "a1a1a1a1-a1a1-a1a1-a1a1-a1a1a1a1a1a1",
            "duration_months": 24,
            "tuition_growth_rate": "0.050000",
            "living_cost_growth_rate": "0.040000",
            "accommodation_type": "shared",
            "display_currency": "INR",
            "exchange_rate": "83.0000000000",
            "exchange_rate_date": "2024-01-01",
            "include_emergency_reserve": True,
            "emergency_reserve_percent": "0.050000",
        })

        funding_resp = await async_client.post("/api/v1/calculations/funding-gap", json={
            "total_cost": cost_resp.json()["total_cost"],
            "savings": "1000000.0000",
            "family_contribution": "500000.0000",
            "confirmed_scholarship": "200000.0000",
            "currency": "INR",
        })

        loan_resp = await async_client.post("/api/v1/calculations/loan", json={
            "principal": funding_resp.json()["funding_gap"],
            "annual_interest_rate": "10.000000",
            "tenure_months": 120,
            "currency": "INR",
        })

        roi_resp = await async_client.post("/api/v1/calculations/roi", json={
            "education_cost": cost_resp.json()["total_cost"],
            "loan_amount": funding_resp.json()["funding_gap"],
            "annual_interest_rate": "10.000000",
            "tenure_months": 120,
            "estimated_take_home_monthly_income": "100000.0000",
            "monthly_living_expenses": "30000.0000",
            "employment_delay_months": 3,
            "currency": "INR",
        })

        request = {
            "cost_calculation": cost_resp.json(),
            "funding_gap": funding_resp.json(),
            "loan_calculation": loan_resp.json(),
            "roi_calculation": roi_resp.json(),
            "scenario_simulation": None,
            "selected_loan_product_id": None,
            "manual_loan_assumptions": None,
        }

        response = await async_client.post("/api/v1/reports", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "report_id" in data
        assert "download_url" in data

    @pytest.mark.asyncio
    async def test_get_report(self, async_client: AsyncClient):
        # Generate a report first
        # ... (similar setup as above)
        pass

    @pytest.mark.asyncio
    async def test_download_report(self, async_client: AsyncClient):
        # Generate and download a report
        pass
