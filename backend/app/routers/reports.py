import asyncio
import hashlib
import logging
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.database import async_session_maker, get_db
from app.models.course import Course
from app.models.financial_plan import FinancialPlan
from app.models.loan_product import LoanProduct
from app.models.report import Report
from app.reports.service import generate_financial_report
from app.routers.calculations import (
    education_cost_calculation,
    funding_gap_calculation,
    loan_calculation,
    roi_calculation,
    scenario_simulation,
)
from app.schemas.calculations import FundingGapRequest
from app.schemas.reports import ReportGenerationRequest, ReportResponse

router = APIRouter()


def path_for(report: Report) -> Path:
    return settings.REPORT_STORAGE_DIR / Path(report.report_storage_key).name


def metadata(report: Report, token: str | None = None) -> ReportResponse:
    return ReportResponse(
        report_id=report.id,
        status="completed",
        access_token=token,
        download_url=f"/api/v1/reports/{report.id}/download",
        created_at=report.created_at,
    )


async def authorized(
    report_id: uuid.UUID, authorization: str = Header(""), db: AsyncSession = Depends(get_db)
) -> Report:
    report = await db.scalar(
        select(Report).options(selectinload(Report.financial_plan)).where(Report.id == report_id)
    )
    token = authorization.removeprefix("Bearer ")
    digest = hashlib.sha256(token.encode()).hexdigest()
    if (
        not authorization.startswith("Bearer ")
        or not report
        or not secrets.compare_digest(report.financial_plan.anonymous_plan_token, digest)
    ):
        raise HTTPException(404, "Report not found")
    return report


async def downloadable(report: Report = Depends(authorized)) -> Report:
    if datetime.now(UTC) - report.created_at.replace(tzinfo=UTC) >= timedelta(hours=1):
        raise HTTPException(410, "Download expired")
    if not path_for(report).is_file():
        raise HTTPException(404, "Report file unavailable")
    return report


@router.post("/reports", response_model=ReportResponse)
async def generate_report(
    request: ReportGenerationRequest, db: AsyncSession = Depends(get_db)
) -> ReportResponse:
    # Never render client-supplied result strings or totals. Recompute each
    # section from its bounded request model using the same pricing rules.
    cost = await education_cost_calculation(request.cost_calculation.request_inputs, db)
    if cost.total_cost != request.cost_calculation.total_cost:
        raise HTTPException(422, "Education cost has changed. Recalculate the plan.")
    request.cost_calculation = cost
    amounts = request.funding_gap.breakdown
    if set(amounts) != {"savings", "family_contribution", "confirmed_scholarships"}:
        raise HTTPException(422, "Incomplete funding breakdown")
    funding = await funding_gap_calculation(
        FundingGapRequest(
            total_cost=cost.total_cost,
            currency=cost.currency,
            savings=amounts["savings"],
            family_contribution=amounts["family_contribution"],
            confirmed_scholarship=amounts["confirmed_scholarships"],
        )
    )
    if funding != request.funding_gap:
        raise HTTPException(422, "Inconsistent cost or funding amounts")
    if request.loan_calculation:
        loan = await loan_calculation(request.loan_calculation.request_inputs)
        if loan.currency != cost.currency or loan.principal != funding.funding_gap:
            raise HTTPException(422, "Loan amount must match funding gap")
        request.loan_calculation = loan
    if request.roi_calculation:
        inputs = request.roi_calculation.request_inputs
        roi = await roi_calculation(inputs)
        if (
            inputs.education_cost != cost.total_cost
            or inputs.currency != cost.currency
            or inputs.loan_amount != funding.funding_gap
            or (
                request.loan_calculation
                and roi.total_repayment != request.loan_calculation.total_repayment
            )
        ):
            raise HTTPException(422, "ROI and repayment assumptions differ")
        request.roi_calculation = roi
    if request.scenario_simulation:
        simulation = await scenario_simulation(request.scenario_simulation.request_inputs)
        baseline = simulation.scenarios.get("expected")
        if (
            not baseline
            or baseline.total_cost != cost.total_cost
            or baseline.funding_gap != funding.funding_gap
            or (
                request.roi_calculation
                and baseline.monthly_surplus != request.roi_calculation.estimated_monthly_surplus
            )
        ):
            raise HTTPException(422, "Scenario baseline differs from the plan")
        request.scenario_simulation = simulation
    course = await db.scalar(
        select(Course).options(selectinload(Course.university)).where(Course.id == cost.course_id)
    )
    if not course:
        raise HTTPException(404, "Course not found")
    product = (
        await db.get(LoanProduct, request.selected_loan_product_id)
        if request.selected_loan_product_id
        else None
    )
    if request.selected_loan_product_id and (not product or product.currency != cost.currency):
        raise HTTPException(422, "Unknown or mismatched product")
    token = secrets.token_urlsafe(32)
    plan = FinancialPlan(
        anonymous_plan_token=hashlib.sha256(token.encode()).hexdigest(),
        course_id=course.id,
        destination_currency=cost.destination_currency,
        display_currency=cost.currency,
        duration_months=cost.duration_months,
        savings=funding.breakdown["savings"],
        family_contribution=funding.breakdown["family_contribution"],
        confirmed_scholarship=funding.breakdown["confirmed_scholarships"],
        expected_loan_amount=request.loan_calculation.principal
        if request.loan_calculation
        else funding.funding_gap,
    )
    report = Report(
        financial_plan=plan,
        report_version="1.1.0",
        report_storage_key=f"reports/{uuid.uuid4()}.pdf",
    )
    db.add(report)
    await db.flush()
    payload = request.model_dump(mode="json", exclude_none=True)
    payload.update(
        university=course.university.name,
        program=course.name,
        city=course.university.city,
        degree=course.degree_type,
        field=course.field_of_study,
        product=product.product_name if product else "Manual",
    )
    path = path_for(report)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        await run_in_threadpool(generate_financial_report, payload, path)
        if not path.stat().st_size:
            raise OSError("Empty report")
        response = metadata(report, token)
        await db.commit()
        return response
    except Exception:
        path.unlink(missing_ok=True)
        await db.rollback()
        raise


@router.get("/reports/{report_id}", response_model=ReportResponse)
async def get_report(report: Report = Depends(downloadable)) -> ReportResponse:
    return metadata(report)


@router.get("/reports/{report_id}/download")
async def download_report(report: Report = Depends(downloadable)) -> FileResponse:
    return FileResponse(path_for(report), media_type="application/pdf", filename="EduFinance.pdf")


@router.delete("/reports/{report_id}", status_code=204)
async def delete_report(
    report: Report = Depends(authorized), db: AsyncSession = Depends(get_db)
) -> None:
    path_for(report).unlink(missing_ok=True)
    await db.delete(report.financial_plan)
    await db.commit()


async def retention_worker() -> None:
    while True:
        try:
            async with async_session_maker() as db:
                expired = await db.scalars(
                    select(Report).where(Report.created_at < datetime.now(UTC) - timedelta(days=7))
                )
                for report in expired:
                    path_for(report).unlink(missing_ok=True)
                    await db.delete(report)
                await db.flush()
                old = await db.scalars(
                    select(FinancialPlan).where(
                        ~FinancialPlan.reports.any(),
                        FinancialPlan.created_at < datetime.now(UTC) - timedelta(days=30),
                    )
                )
                for plan in old:
                    await db.delete(plan)
                await db.commit()
        except Exception:
            logging.exception("Report cleanup failed")
        await asyncio.sleep(3600)
