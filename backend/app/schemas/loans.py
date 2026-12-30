from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PaginationParams(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int


class LenderSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    country: str
    website_url: str


class LoanTermSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    interest_rate_min: Decimal
    interest_rate_max: Decimal
    interest_type: str
    fixed_or_floating: str
    processing_fee: Decimal
    collateral_requirement: str | None = None
    moratorium_months: int
    repayment_tenure_months: int
    interest_accrual_method: str
    capitalization_method: str
    effective_from: date
    effective_until: date | None = None
    verification_status: str


class LoanProductItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lender_id: UUID
    product_name: str
    currency: str
    min_loan_amount: Decimal
    max_loan_amount: Decimal
    status: str
    lender: LenderSummary
    latest_term: LoanTermSchema | None = None


class LoanProductListResponse(BaseModel):
    items: list[LoanProductItem]
    pagination: PaginationParams


class LoanProductDetailResponse(BaseModel):
    id: UUID
    lender_id: UUID
    product_name: str
    currency: str
    min_loan_amount: Decimal
    max_loan_amount: Decimal
    status: str
    created_at: datetime
    updated_at: datetime
    lender: LenderSummary
    latest_term: LoanTermSchema | None = None
