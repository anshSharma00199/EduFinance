from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute
from sqlalchemy.sql.elements import ColumnElement

from app.core.database import get_db
from app.models.country import Country
from app.models.course import Course
from app.models.university import University
from app.schemas.universities import (
    CountryInfo,
    CourseSummary,
    PaginationParams,
    UniversityDetail,
    UniversityDetailResponse,
    UniversityItem,
    UniversityListResponse,
)

router = APIRouter()


def _ilike(column: InstrumentedAttribute[str], pattern: str) -> ColumnElement[bool]:
    """Database-agnostic case-insensitive LIKE."""
    from sqlalchemy import func

    return func.lower(column).like(func.lower(pattern))


@router.get("/universities", response_model=UniversityListResponse)
async def list_universities(
    slug: str | None = Query(None, max_length=255),
    search: str | None = Query(None, description="Search by name or city"),
    city: str | None = Query(None, description="Filter by city"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
) -> UniversityListResponse:
    query = select(University).where(University.status == "active")

    if slug:
        query = query.where(University.slug == slug)
    if search:
        query = query.where(
            or_(
                _ilike(University.name, f"%{search}%"),
                _ilike(University.slug, f"%{search}%"),
                _ilike(University.city, f"%{search}%"),
            )
        )

    if city:
        query = query.where(_ilike(University.city, f"%{city}%"))

    query = query.order_by(University.name)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    universities = result.scalars().all()

    items = [
        UniversityItem(
            id=u.id,
            name=u.name,
            slug=u.slug,
            city=u.city,
            country_id=u.country_id,
            website_url=u.website_url,
            description=u.description,
        )
        for u in universities
    ]

    return UniversityListResponse(
        items=items,
        pagination=PaginationParams(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=(total + page_size - 1) // page_size,
        ),
    )


@router.get("/universities/{university_id}", response_model=UniversityDetailResponse)
async def get_university(
    university_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> UniversityDetailResponse:
    result = await db.execute(
        select(University).where(University.id == university_id, University.status == "active")
    )
    university = result.scalar_one_or_none()

    if not university:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("University", university_id)

    country_result = await db.execute(select(Country).where(Country.id == university.country_id))
    country = country_result.scalar_one_or_none()

    # Load courses for this university
    courses_result = await db.execute(
        select(Course).where(Course.university_id == university_id, Course.status == "active")
    )
    courses = courses_result.scalars().all()

    course_summaries = [CourseSummary.model_validate(c) for c in courses]

    return UniversityDetailResponse(
        id=university.id,
        university=UniversityDetail(
            id=university.id,
            name=university.name,
            slug=university.slug,
            city=university.city,
            country_id=university.country_id,
            website_url=university.website_url,
            description=university.description,
            status=university.status,
            created_at=university.created_at,
            updated_at=university.updated_at,
        ),
        country=CountryInfo.model_validate(country) if country else None,
        courses=course_summaries,
    )
