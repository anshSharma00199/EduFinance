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


@router.get("/courses/{course_id}", response_model=CourseDetailResponse)
async def get_course(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
):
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

    source_records = []
    for t in tuition_records:
        if t.source_record_id:
            src_result = await db.execute(
                select(SourceRecord).where(SourceRecord.id == t.source_record_id)
            )
            src = src_result.scalar_one_or_none()
            if src:
                source_records.append(src)

    return CourseDetailResponse(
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
