from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.scholarship import Scholarship
    from app.models.tuition import TuitionRecord
    from app.models.university import University


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    university_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("universities.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(250), nullable=False)
    degree_type: Mapped[str] = mapped_column(String(100), nullable=False)
    field_of_study: Mapped[str] = mapped_column(String(100), nullable=False)
    duration_months: Mapped[int] = mapped_column(Integer, nullable=False)
    study_mode: Mapped[str] = mapped_column(String(50), nullable=False, default="full_time", server_default="full_time")
    currency_code: Mapped[str] = mapped_column(String(3), nullable=False, default="USD", server_default="USD")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active", server_default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    university: Mapped[University] = relationship(back_populates="courses")
    tuition_records: Mapped[list[TuitionRecord]] = relationship(back_populates="course", cascade="all, delete-orphan")
    scholarships: Mapped[list[Scholarship]] = relationship(back_populates="course", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_courses_university_id", "university_id"),
        Index("ix_courses_slug", "slug"),
        Index("ix_courses_name", "name"),
        Index("ix_courses_field_of_study", "field_of_study"),
    )

    def __repr__(self) -> str:
        return f"<Course(id={self.id}, name={self.name}, degree_type={self.degree_type})>"
