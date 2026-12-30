from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.calculations import (
    EducationCostResponse,
    FundingGapResponse,
    LoanCalculationResponse,
    ROICalculationResponse,
    ScenarioSimulationResponse,
)


class ReportGenerationRequest(BaseModel):
    cost_calculation: EducationCostResponse
    funding_gap: FundingGapResponse
    loan_calculation: LoanCalculationResponse | None = None
    roi_calculation: ROICalculationResponse | None = None
    scenario_simulation: ScenarioSimulationResponse | None = None
    selected_loan_product_id: UUID | None = None
    manual_loan_assumptions: dict | None = None


class ReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    access_token: str | None = None
    report_id: UUID
    status: str
    download_url: str | None = None
    created_at: datetime
