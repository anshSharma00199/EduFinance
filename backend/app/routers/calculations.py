import uuid
from dataclasses import asdict
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.financial_engine import (
    calculate_education_cost,
    calculate_funding_gap,
    calculate_roi,
    simulate_financial_scenario,
)
from app.financial_engine.currency import ExchangeRate
from app.financial_engine.scenarios import ScenarioAdjustments
from app.models.course import Course
from app.models.living_cost import LivingCostRecord
from app.models.tuition import TuitionRecord
from app.schemas.calculations import (
    AmortizationEntry,
    CashFlowEntry,
    CostBreakdownItem,
    EducationCostRequest,
    EducationCostResponse,
    ExchangeRateInfo,
    FundingGapRequest,
    FundingGapResponse,
    LoanCalculationRequest,
    LoanCalculationResponse,
    ROICalculationRequest,
    ROICalculationResponse,
    ScenarioComparison,
    ScenarioResult,
    ScenarioSimulationRequest,
    ScenarioSimulationResponse,
)

router = APIRouter()


@router.post("/calculations/education-cost", response_model=EducationCostResponse)
async def education_cost_calculation(
    request: EducationCostRequest,
    db: AsyncSession = Depends(get_db),
) -> EducationCostResponse:

    from sqlalchemy.orm import selectinload

    course = await db.scalar(
        select(Course)
        .options(selectinload(Course.university))
        .where(Course.id == request.course_id, Course.status == "active")
    )
    if not course or course.university.status != "active":
        raise HTTPException(404, "Course not found")
    uni = course.university
    today = date.today()
    tuition = await db.scalar(
        select(TuitionRecord)
        .where(
            TuitionRecord.course_id == course.id,
            TuitionRecord.verification_status == "verified",
            TuitionRecord.fee_category == "tuition",
            TuitionRecord.currency == course.currency_code,
            TuitionRecord.billing_period == "annual",
            TuitionRecord.effective_from <= today,
            (TuitionRecord.effective_until.is_(None)) | (TuitionRecord.effective_until >= today),
        )
        .order_by(TuitionRecord.effective_from.desc(), TuitionRecord.id)
        .limit(1)
    )
    annual = request.annual_tuition or (tuition.amount if tuition else None)
    if annual is None:
        raise HTTPException(
            422, "Enter annual tuition. No current verified annual price is available."
        )
    housing = (
        "off_campus_shared"
        if request.accommodation_type == "shared"
        else request.accommodation_type
    )
    rows = await db.scalars(
        select(LivingCostRecord)
        .where(
            LivingCostRecord.country_id == uni.country_id,
            LivingCostRecord.city == uni.city,
            LivingCostRecord.currency == course.currency_code,
            LivingCostRecord.billing_period == "monthly",
            LivingCostRecord.effective_from <= today,
            (LivingCostRecord.effective_until.is_(None))
            | (LivingCostRecord.effective_until >= today),
            (LivingCostRecord.expense_category != "accommodation")
            | (LivingCostRecord.accommodation_type == housing),
        )
        .order_by(LivingCostRecord.effective_from.desc(), LivingCostRecord.id)
    )
    categories: dict[str, Decimal] = {}
    for row in rows:
        categories.setdefault(row.expense_category, row.amount)
    if not request.monthly_living_cost and "accommodation" not in categories:
        raise HTTPException(
            422, "Enter monthly living expenses. No current housing estimate is available."
        )
    monthly = request.monthly_living_cost or sum(categories.values(), Decimal(0))
    rate = Decimal(1) if course.currency_code == request.display_currency else request.exchange_rate
    fx = ExchangeRate(
        course.currency_code,
        request.display_currency,
        rate,
        "manual",
        request.exchange_rate_date.isoformat(),
    )
    result = calculate_education_cost(
        annual,
        request.duration_months,
        request.tuition_growth_rate,
        request.living_cost_growth_rate,
        monthly,
        housing,
        request.display_currency,
        fx,
        request.include_emergency_reserve,
        request.emergency_reserve_percent,
    )
    manual = request.annual_tuition is not None
    if manual:
        result.warnings.append("Tuition entered manually. Confirm with the university.")
    result.warnings.append(
        "Living costs are estimates. Include insurance, fees and travel in your budget."
    )
    return EducationCostResponse(
        request_inputs=request,
        course_id=course.id,
        duration_months=request.duration_months,
        base_tuition=annual,
        monthly_living_cost=monthly,
        calculation_id=uuid.uuid4(),
        currency=result.currency,
        destination_currency=result.destination_currency,
        total_cost=result.total_cost,
        cost_breakdown=[
            CostBreakdownItem.model_validate(
                {**asdict(item), "is_estimated": manual or item.is_estimated}
            )
            for item in result.expense_records
        ],
        exchange_rate=ExchangeRateInfo.model_validate(asdict(fx)),
        assumptions=result.assumptions,
        sources=[
            {
                "category": "tuition",
                "source": "manual" if manual else "verified",
                "record_id": str(tuition.id) if tuition and not manual else None,
            },
            {
                "category": "living",
                "source": "manual" if request.monthly_living_cost else "estimated",
            },
        ],
        warnings=result.warnings,
        calculation_version=result.calculation_version,
    )


@router.post("/calculations/funding-gap", response_model=FundingGapResponse)
async def funding_gap_calculation(
    request: FundingGapRequest,
) -> FundingGapResponse:
    result = calculate_funding_gap(
        total_cost=request.total_cost,
        savings=request.savings,
        family_contribution=request.family_contribution,
        confirmed_scholarships=request.confirmed_scholarship,
        currency=request.currency,
    )

    return FundingGapResponse(
        breakdown=result.breakdown,
        total_cost=result.total_cost.quantize(Decimal("0.0001")),
        confirmed_funding=result.confirmed_funding.quantize(Decimal("0.0001")),
        funding_gap=result.funding_gap.quantize(Decimal("0.0001")),
        surplus=result.surplus.quantize(Decimal("0.0001")),
        currency=result.currency,
    )


@router.post("/calculations/loan", response_model=LoanCalculationResponse)
async def loan_calculation(
    request: LoanCalculationRequest,
) -> LoanCalculationResponse:
    # Convert percentage to decimal (e.g., 10% -> 0.10)
    annual_rate_decimal = request.annual_interest_rate / Decimal("100")

    from app.financial_engine.repayment import repayment

    draws = [(d.draw_date, d.amount) for d in request.disbursement_schedule or []]
    try:
        plan = repayment(
            request.principal,
            annual_rate_decimal,
            request.tenure_months,
            request.currency,
            request.moratorium_months,
            request.interest_during_moratorium,
            draws,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    schedule = plan.schedule
    return LoanCalculationResponse(
        request_inputs=request,
        calculation_id=uuid.uuid4(),
        principal=request.principal,
        annual_interest_rate=request.annual_interest_rate,
        tenure_months=request.tenure_months,
        monthly_emi=schedule.entries[0].emi,
        total_interest=plan.total - request.principal,
        total_repayment=plan.total,
        currency=request.currency,
        moratorium_interest=plan.accrued,
        amortization_schedule=[
            AmortizationEntry.model_validate(asdict(entry)) for entry in schedule.entries
        ],
        assumptions=plan.assumptions,
        warnings=[],
        calculation_version="1.1.0",
    )


@router.post("/calculations/roi", response_model=ROICalculationResponse)
async def roi_calculation(
    request: ROICalculationRequest,
) -> ROICalculationResponse:
    # Convert percentage to decimal (e.g., 10% -> 0.10)
    annual_rate_decimal = request.annual_interest_rate / Decimal("100")

    result = calculate_roi(
        education_cost=request.education_cost,
        study_duration_months=request.study_duration_months,
        moratorium_months=request.moratorium_months,
        interest_during_moratorium=request.interest_during_moratorium,
        loan_amount=request.loan_amount,
        annual_interest_rate=annual_rate_decimal,
        tenure_months=request.tenure_months,
        estimated_take_home_monthly_income=request.estimated_take_home_monthly_income,
        monthly_living_expenses=request.monthly_living_expenses,
        employment_delay_months=request.employment_delay_months,
        currency=request.currency,
    )

    return ROICalculationResponse(
        calculation_id=uuid.uuid4(),
        monthly_emi=result.monthly_emi,
        request_inputs=request,
        estimated_monthly_surplus=result.estimated_monthly_surplus,
        total_repayment=result.total_repayment,
        total_interest=result.total_interest,
        cash_flow_projection=[
            CashFlowEntry.model_validate(asdict(entry)) for entry in result.cash_flow_projection
        ],
        break_even_month=result.break_even_month,
        assumptions=result.assumptions,
        warnings=result.warnings,
        calculation_version=result.calculation_version,
    )


@router.post("/calculations/scenarios", response_model=ScenarioSimulationResponse)
async def scenario_simulation(
    request: ScenarioSimulationRequest,
) -> ScenarioSimulationResponse:
    # Convert exchange_rate string to ExchangeRate object if needed
    base_inputs = request.base_inputs.model_dump(mode="json")
    if isinstance(base_inputs.get("exchange_rate"), str):
        base_inputs["exchange_rate"] = ExchangeRate(
            base_currency=base_inputs.get("base_currency", "USD"),
            quote_currency=base_inputs.get("display_currency", "INR"),
            rate=Decimal(base_inputs["exchange_rate"]),
            provider="manual",
            observed_at=base_inputs.get("exchange_rate_date", "2024-01-01"),
        )

    result = simulate_financial_scenario(
        base_inputs=base_inputs,
        scenario_adjustments={
            k: ScenarioAdjustments(**v.model_dump())
            for k, v in request.scenario_adjustments.items()
        },
    )

    return ScenarioSimulationResponse(
        request_inputs=request,
        calculation_id=uuid.uuid4(),
        scenarios={
            name: ScenarioResult.model_validate(asdict(sc)) for name, sc in result.scenarios.items()
        },
        comparison=ScenarioComparison.model_validate(asdict(result.comparison)),
        calculation_version=result.calculation_version,
    )
