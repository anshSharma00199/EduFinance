from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.course import Course
from app.models.source_record import SourceRecord
from app.models.tuition import TuitionRecord
from app.schemas.courses import CourseDetailResponse, SourceRecordSchema, TuitionRecordSchema

router = APIRouter()


@router.get("/courses")
async def catalog(db: AsyncSession = Depends(get_db)) -> list[dict[str, str | int]]:
    from app.models.university import University

    rows = await db.execute(
        select(Course, University.name)
        .join(Course.university)
        .where(Course.status == "active", University.status == "active")
        .order_by(University.name, Course.name)
    )
    return [
        {
            "id": str(c.id),
            "name": f"{c.name} ({name})",
            "university": name,
            "duration_months": c.duration_months,
        }
        for c, name in rows
    ]


@router.get("/courses/{course_id}", response_model=CourseDetailResponse)
async def get_course(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> CourseDetailResponse:
    result = await db.execute(
        select(Course)
        .options(selectinload(Course.university))
        .where(Course.id == course_id, Course.status == "active")
    )
    course = result.scalar_one_or_none()

    if not course:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Course", course_id)

    tuition_result = await db.execute(
        select(TuitionRecord)
        .where(TuitionRecord.course_id == course_id)
        .order_by(TuitionRecord.effective_from.desc())
    )
    tuition_records = tuition_result.scalars().all()

    ids = {t.source_record_id for t in tuition_records if t.source_record_id}
    source_records = (await db.scalars(select(SourceRecord).where(SourceRecord.id.in_(ids)))).all()

    return CourseDetailResponse(
        university_id=course.university_id,
        id=course.id,
        name=course.name,
        slug=course.slug,
        degree_type=course.degree_type,
        field_of_study=course.field_of_study,
        duration_months=course.duration_months,
        study_mode=course.study_mode,
        currency_code=course.currency_code,
        status=course.status,
        created_at=course.created_at,
        updated_at=course.updated_at,
        tuition_records=[TuitionRecordSchema.model_validate(t) for t in tuition_records],
        source_records=[SourceRecordSchema.model_validate(s) for s in source_records],
    )
