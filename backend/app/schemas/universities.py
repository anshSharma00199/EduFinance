from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PaginationParams(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int


class UniversityItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    city: str
    country_id: UUID
    website_url: str
    description: str | None = None


class UniversityDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    city: str
    country_id: UUID
    website_url: str
    description: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime


class CountryInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    iso_code: str
    currency_code: str


class CourseSummary(BaseModel):
    university_id: UUID
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    degree_type: str
    field_of_study: str
    duration_months: int
    study_mode: str
    currency_code: str


class UniversityListResponse(BaseModel):
    items: list[UniversityItem]
    pagination: PaginationParams


class UniversityDetailResponse(BaseModel):
    id: UUID
    university: UniversityDetail
    country: CountryInfo | None = None
    courses: list[CourseSummary] = []
