import uuid
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.financial_engine import (
    calculate_education_cost,
    calculate_emi,
    calculate_funding_gap,
    calculate_roi,
    generate_amortization_schedule,
    simulate_financial_scenario,
)
from app.financial_engine.currency import ExchangeRate
from app.models.country import Country
from app.models.course import Course
from app.models.living_cost import LivingCostRecord
from app.models.tuition import TuitionRecord
from app.schemas.calculations import (
    EducationCostRequest,
    EducationCostResponse,
    FundingGapRequest,
    FundingGapResponse,
    LoanCalculationRequest,
    LoanCalculationResponse,
    ROICalculationRequest,
    ROICalculationResponse,
    ScenarioSimulationRequest,
    ScenarioSimulationResponse,
)

router = APIRouter()


@router.post("/calculations/education-cost", response_model=EducationCostResponse)
async def education_cost_calculation(
    request: EducationCostRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        from sqlalchemy.orm import selectinload
        course_result = await db.execute(
            select(Course)
            .options(selectinload(Course.university))
            .where(Course.id == request.course_id)
        )
        course = course_result.scalar_one_or_none()
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

        tuition_result = await db.execute(
            select(TuitionRecord)
            .where(TuitionRecord.course_id == request.course_id)
            .order_by(TuitionRecord.effective_from.desc())
        )
        tuition_records = tuition_result.scalars().all()
        if not tuition_records:
            raise HTTPException(status_code=404, detail="No tuition data available for this course")

        latest_tuition = tuition_records[0]

        # Access university data directly (eagerly loaded)
        university = course.university
        country_result = await db.execute(
            select(Country).where(Country.id == university.country_id)
        )
        country = country_result.scalar_one_or_none()
        if not country:
            raise HTTPException(status_code=404, detail="Country not found for university")

        living_result = await db.execute(
            select(LivingCostRecord)
            .where(
                LivingCostRecord.country_id == country.id,
                LivingCostRecord.city == university.city,
                LivingCostRecord.accommodation_type == request.accommodation_type,
                LivingCostRecord.expense_category == "accommodation",
            )
            .order_by(LivingCostRecord.effective_from.desc())
        )
        living_record = living_result.scalar_one_or_none()

        monthly_living = Decimal("1500")
        if living_record:
            monthly_living = living_record.amount

        exchange_rate = ExchangeRate(
            base_currency=latest_tuition.currency,
            quote_currency=request.display_currency,
            rate=request.exchange_rate,
            provider="manual",
            observed_at=request.exchange_rate_date.isoformat(),
        )

        result = calculate_education_cost(
            base_tuition=latest_tuition.amount,
            duration_months=request.duration_months,
            annual_tuition_growth=request.tuition_growth_rate,
            annual_living_cost_growth=request.living_cost_growth_rate,
            monthly_living_cost=monthly_living,
            accommodation_type=request.accommodation_type,
            display_currency=request.display_currency,
            exchange_rate=exchange_rate,
            include_emergency_reserve=request.include_emergency_reserve,
            emergency_reserve_percent=request.emergency_reserve_percent,
        )

        return EducationCostResponse(
            calculation_id=uuid.uuid4(),
            currency=result.currency,
            destination_currency=result.destination_currency,
            total_cost=result.total_cost,
            cost_breakdown=[item.__dict__ for item in result.expense_records],
            exchange_rate={
                "base_currency": result.exchange_rate.base_currency,
                "quote_currency": result.exchange_rate.quote_currency,
                "rate": str(result.exchange_rate.rate),
                "observed_at": result.exchange_rate.observed_at,
            },
            assumptions=result.assumptions,
            sources=[],
            warnings=result.warnings,
            calculation_version=result.calculation_version,
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/calculations/funding-gap", response_model=FundingGapResponse)
async def funding_gap_calculation(
    request: FundingGapRequest,
):
    result = calculate_funding_gap(
        total_cost=request.total_cost,
        savings=request.savings,
        family_contribution=request.family_contribution,
        confirmed_scholarships=request.confirmed_scholarship,
        currency=request.currency,
    )

    return FundingGapResponse(
        total_cost=result.total_cost,
        confirmed_funding=result.confirmed_funding,
        funding_gap=result.funding_gap,
        surplus=result.surplus,
        currency=result.currency,
    )


@router.post("/calculations/loan", response_model=LoanCalculationResponse)
async def loan_calculation(
    request: LoanCalculationRequest,
):
    # Convert percentage to decimal (e.g., 10% -> 0.10)
    annual_rate_decimal = request.annual_interest_rate / Decimal("100")
    
    emi_result = calculate_emi(
        principal=request.principal,
        annual_interest_rate=annual_rate_decimal,
        tenure_months=request.tenure_months,
        currency=request.currency,
    )

    schedule = generate_amortization_schedule(
        principal=request.principal,
        annual_interest_rate=annual_rate_decimal,
        tenure_months=request.tenure_months,
        start_date=date.today(),
        currency=request.currency,
    )

    return LoanCalculationResponse(
        calculation_id=uuid.uuid4(),
        principal=emi_result.principal,
        annual_interest_rate=emi_result.annual_interest_rate,
        tenure_months=emi_result.tenure_months,
        monthly_emi=emi_result.emi,
        total_interest=emi_result.total_interest,
        total_repayment=emi_result.total_repayment,
        currency=emi_result.currency,
        amortization_schedule=[
            {
                "period": e.period,
                "payment_date": e.payment_date.isoformat(),
                "opening_balance": str(e.opening_balance),
                "interest_component": str(e.interest_component),
                "principal_component": str(e.principal_component),
                "emi": str(e.emi),
                "closing_balance": str(e.closing_balance),
            }
            for e in schedule.entries
        ],
        assumptions=emi_result.assumptions,
        warnings=[],
        calculation_version=emi_result.calculation_version,
    )


@router.post("/calculations/roi", response_model=ROICalculationResponse)
async def roi_calculation(
    request: ROICalculationRequest,
):
    # Convert percentage to decimal (e.g., 10% -> 0.10)
    annual_rate_decimal = request.annual_interest_rate / Decimal("100")
    
    result = calculate_roi(
        education_cost=request.education_cost,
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
        estimated_monthly_surplus=result.estimated_monthly_surplus,
        total_repayment=result.total_repayment,
        total_interest=result.total_interest,
        cash_flow_projection=[
            {
                "period": c.period,
                "period_label": c.period_label,
                "income": str(c.income),
                "living_expenses": str(c.living_expenses),
                "loan_emi": str(c.loan_emi),
                "net_cash_flow": str(c.net_cash_flow),
                "cumulative_cash_flow": str(c.cumulative_cash_flow),
            }
            for c in result.cash_flow_projection
        ],
        break_even_month=result.break_even_month,
        assumptions=result.assumptions,
        warnings=result.warnings,
        calculation_version=result.calculation_version,
    )


@router.post("/calculations/scenarios", response_model=ScenarioSimulationResponse)
async def scenario_simulation(
    request: ScenarioSimulationRequest,
):
    # Convert exchange_rate string to ExchangeRate object if needed
    base_inputs = request.base_inputs.copy()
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
        scenario_adjustments=request.scenario_adjustments,
    )

    scenarios_dict = {}
    for name, sc in result.scenarios.items():
        scenarios_dict[name] = {
            "scenario_name": sc.scenario_name,
            "total_cost": str(sc.total_cost),
            "funding_gap": str(sc.funding_gap),
            "monthly_emi": str(sc.monthly_emi),
            "total_repayment": str(sc.total_repayment),
            "monthly_surplus": str(sc.monthly_surplus),
            "break_even_month": sc.break_even_month,
            "assumptions": sc.assumptions,
            "warnings": sc.warnings,
        }

    return ScenarioSimulationResponse(
        calculation_id=uuid.uuid4(),
        scenarios=scenarios_dict,
        comparison={
            "cost_range": {k: str(v) for k, v in result.comparison.cost_range.items()},
            "emi_range": {k: str(v) for k, v in result.comparison.emi_range.items()},
            "surplus_range": {k: str(v) for k, v in result.comparison.surplus_range.items()},
        },
        calculation_version=result.calculation_version,
    )
