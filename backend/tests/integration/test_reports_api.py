from datetime import UTC, datetime, timedelta

import pytest
from httpx import AsyncClient
from sqlalchemy import select, update

from app.core.config import settings
from app.models.financial_plan import FinancialPlan
from app.models.report import Report


class TestReportsAPI:
    @pytest.fixture
    async def payload(self, async_client: AsyncClient, monkeypatch, tmp_path):
        monkeypatch.setattr(settings, "REPORT_STORAGE_DIR", tmp_path)
        # First create a calculation to use for report
        cost_resp = await async_client.post(
            "/api/v1/calculations/education-cost",
            json={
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
            },
        )

        funding_resp = await async_client.post(
            "/api/v1/calculations/funding-gap",
            json={
                "total_cost": cost_resp.json()["total_cost"],
                "savings": "1000000.0000",
                "family_contribution": "500000.0000",
                "confirmed_scholarship": "200000.0000",
                "currency": "INR",
            },
        )

        loan_resp = await async_client.post(
            "/api/v1/calculations/loan",
            json={
                "principal": funding_resp.json()["funding_gap"],
                "annual_interest_rate": "10.000000",
                "tenure_months": 120,
                "currency": "INR",
            },
        )

        roi_resp = await async_client.post(
            "/api/v1/calculations/roi",
            json={
                "education_cost": cost_resp.json()["total_cost"],
                "loan_amount": funding_resp.json()["funding_gap"],
                "annual_interest_rate": "10.000000",
                "tenure_months": 120,
                "estimated_take_home_monthly_income": "100000.0000",
                "monthly_living_expenses": "30000.0000",
                "employment_delay_months": 3,
                "currency": "INR",
            },
        )

        request = {
            "cost_calculation": cost_resp.json(),
            "funding_gap": funding_resp.json(),
            "loan_calculation": loan_resp.json(),
            "roi_calculation": roi_resp.json(),
            "scenario_simulation": None,
            "selected_loan_product_id": None,
            "manual_loan_assumptions": None,
        }

        return request

    async def test_generate_report(self, async_client, payload):
        response = await async_client.post("/api/v1/reports", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "report_id" in data
        assert "download_url" in data

        url = data["download_url"]
        path = url.removesuffix("/download")
        headers = {"Authorization": "Bearer " + data["access_token"]}
        assert (await async_client.get(url)).status_code == 404
        assert (await async_client.get(path, headers=headers)).status_code == 200
        assert (await async_client.get(url, headers=headers)).content.startswith(b"%PDF")
        assert (await async_client.delete(path, headers=headers)).status_code == 204
        assert (await async_client.get(url, headers=headers)).status_code == 404

    async def test_download_expiry(self, async_client, payload, test_session):
        data = (await async_client.post("/api/v1/reports", json=payload)).json()
        headers = {"Authorization": "Bearer " + data["access_token"]}
        url = data["download_url"]
        await test_session.execute(
            update(Report).values(created_at=datetime.now(UTC) - timedelta(hours=2))
        )
        await test_session.commit()
        assert (await async_client.get(url, headers=headers)).status_code == 410
        assert (
            await async_client.delete(url.removesuffix("/download"), headers=headers)
        ).status_code == 204

    async def test_renderer_failure_rolls_back(
        self, async_client, payload, test_session, monkeypatch, tmp_path
    ):
        def fail(_data, path):
            path.write_bytes(b"partial")
            raise OSError("simulated output failure")

        monkeypatch.setattr("app.routers.reports.generate_financial_report", fail)
        with pytest.raises(OSError, match="simulated output failure"):
            await async_client.post("/api/v1/reports", json=payload)
        assert not list(tmp_path.iterdir())
        assert await test_session.scalar(select(Report)) is None
        assert await test_session.scalar(select(FinancialPlan)) is None

    async def test_reject_mismatched_cost(self, async_client, payload):
        payload["cost_calculation"]["total_cost"] = "1"
        assert (await async_client.post("/api/v1/reports", json=payload)).status_code == 422
