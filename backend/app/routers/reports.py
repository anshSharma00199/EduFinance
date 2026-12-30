import uuid
from decimal import Decimal
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.models.financial_plan import FinancialPlan
from app.models.report import Report
from app.schemas.reports import ReportGenerationRequest, ReportResponse

router = APIRouter()


@router.post("/reports", response_model=ReportResponse)
async def generate_report(
    request: ReportGenerationRequest,
    db: AsyncSession = Depends(get_db),
):
    plan_token = str(uuid.uuid4())
    plan = FinancialPlan(
        anonymous_plan_token=plan_token,
        course_id=uuid.UUID("a1a1a1a1-a1a1-a1a1-a1a1-a1a1a1a1a1a1"),
        destination_currency="USD",
        display_currency="INR",
        duration_months=24,
        savings=Decimal("0"),
        family_contribution=Decimal("0"),
        confirmed_scholarship=Decimal("0"),
        expected_loan_amount=Decimal("0"),
    )
    db.add(plan)
    await db.flush()

    report = Report(
        financial_plan_id=plan.id,
        report_version="1.0.0",
        report_storage_key=f"reports/{plan_token}.pdf",
    )
    db.add(report)
    await db.commit()

    storage_dir = Path(settings.REPORT_STORAGE_DIR)
    storage_dir.mkdir(parents=True, exist_ok=True)
    report_path = storage_dir / f"{plan_token}.pdf"

    from app.reports.service import generate_financial_report
    generate_financial_report(
        request.dict(),
        report_path,
    )

    return ReportResponse(
        report_id=report.id,
        status="completed",
        download_url=f"/api/v1/reports/{report.id}/download",
        created_at=report.created_at,
    )


@router.get("/reports/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Report).where(Report.id == report_id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return ReportResponse(
        report_id=report.id,
        status="completed",
        download_url=f"/api/v1/reports/{report.id}/download",
        created_at=report.created_at,
    )


@router.get("/reports/{report_id}/download")
async def download_report(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Report).where(Report.id == report_id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    storage_dir = Path(settings.REPORT_STORAGE_DIR)
    report_path = storage_dir / Path(report.report_storage_key).name

    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Report file not found")

    return FileResponse(
        path=report_path,
        filename=f"edufinance-report-{report_id}.pdf",
        media_type="application/pdf",
    )
