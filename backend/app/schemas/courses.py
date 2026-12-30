from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TuitionRecordSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    academic_year: str
    fee_category: str
    amount: Decimal
    currency: str
    billing_period: str
    effective_from: date
    effective_until: date | None = None
    verification_status: str


class SourceRecordSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    data_source_id: UUID
    entity_type: str
    entity_id: str
    retrieved_at: datetime
    published_at: datetime | None = None
    verified_at: datetime | None = None
    valid_from: date | None = None
    valid_until: date | None = None
    verification_status: str
    evidence_reference: str | None = None


class CourseDetailResponse(BaseModel):
    university_id: UUID
    id: UUID
    name: str
    slug: str
    degree_type: str
    field_of_study: str
    duration_months: int
    study_mode: str
    currency_code: str
    status: str
    created_at: datetime
    updated_at: datetime
    tuition_records: list[TuitionRecordSchema] = []
    source_records: list[SourceRecordSchema] = []
