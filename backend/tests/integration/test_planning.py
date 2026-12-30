from datetime import date
from decimal import Decimal

from sqlalchemy import select

from app.models.tuition import TuitionRecord

BASE = "/api/v1/calculations/"
LOAN = {"principal": "1000000", "annual_interest_rate": "10.5", "tenure_months": 120, "currency": "INR"}


async def test_repayment_and_roi_reconcile(async_client):
    inputs = dict(LOAN, moratorium_months=12)
    response = await async_client.post(BASE + "loan", json=inputs)
    assert response.status_code == 200
    loan = response.json()
    assert Decimal(loan["moratorium_interest"]) == 105000
    assert Decimal(loan["annual_interest_rate"]) == Decimal("10.5")
    payments = sum(Decimal(row["emi"]) for row in loan["amortization_schedule"])
    assert payments == Decimal(loan["total_repayment"])
    assert Decimal(loan["amortization_schedule"][-1]["closing_balance"]) == 0
    inputs["loan_amount"] = inputs.pop("principal")
    response = await async_client.post(
        BASE + "roi",
        json=dict(
            inputs,
            education_cost="1300000",
            estimated_take_home_monthly_income="80000",
            monthly_living_expenses="15000",
            employment_delay_months=4,
        ),
    )
    roi = response.json()
    assert loan["monthly_emi"] == roi["monthly_emi"]
    assert sum(Decimal(row["loan_emi"]) for row in roi["cash_flow_projection"]) == payments


async def test_partial_draws_and_separate_interest(async_client):
    draws = [{"amount": "500000", "date": "2026-01-01"}, {"amount": "500000", "date": "2026-07-01"}]
    inputs = dict(
        LOAN, moratorium_months=12, interest_during_moratorium="paid", disbursement_schedule=draws
    )
    result = (await async_client.post(BASE + "loan", json=inputs)).json()
    assert Decimal(result["moratorium_interest"]) == 78750
    assert Decimal(result["total_repayment"]) == 78750 + sum(
        Decimal(row["emi"]) for row in result["amortization_schedule"]
    )
    draws.pop()
    assert (await async_client.post(BASE + "loan", json=inputs)).status_code == 422


async def test_manual_cost_and_partial_year(async_client, test_session):
    row = await test_session.scalar(select(TuitionRecord))
    row.effective_until = date(2024, 12, 31)
    await test_session.commit()
    data = {
        "course_id": str(row.course_id),
        "display_currency": "USD",
        "duration_months": 18,
        "tuition_growth_rate": "0",
        "living_cost_growth_rate": "0",
        "monthly_living_cost": "1000",
        "exchange_rate": "84",
        "exchange_rate_date": "2026-01-01",
        "accommodation_type": "shared",
    }
    assert (await async_client.post(BASE + "education-cost", json=data)).status_code == 422
    result = (
        await async_client.post(BASE + "education-cost", json=dict(data, annual_tuition="12000"))
    ).json()
    assert Decimal(result["total_cost"]) == 37800
    assert result["sources"][0]["source"] == "manual"
    assert result["cost_breakdown"][0]["is_estimated"]


async def test_bound_requests(async_client):
    assert (
        await async_client.post(
            BASE + "scenarios", json={"base_inputs": {}, "scenario_adjustments": {}}
        )
    ).status_code == 422
    assert (await async_client.post(BASE + "loan", content=b" " * 65537)).status_code == 413
