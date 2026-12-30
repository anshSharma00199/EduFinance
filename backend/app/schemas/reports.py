from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ReportGenerationRequest(BaseModel):
    cost_calculation: dict
    funding_gap: dict
    loan_calculation: dict | None = None
    roi_calculation: dict | None = None
    scenario_simulation: dict | None = None
    selected_loan_product_id: UUID | None = None
    manual_loan_assumptions: dict | None = None


class ReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    report_id: UUID
    status: str
    download_url: str | None = None
    created_at: datetime
