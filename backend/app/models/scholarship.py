from __future__ import annotations

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Index, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.course import Course
    from app.models.source_record import SourceRecord


class Scholarship(Base):
    __tablename__ = "scholarships"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    eligibility_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    application_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False, default="unverified", server_default="unverified")
    source_record_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("source_records.id"), nullable=True)

    course: Mapped[Course] = relationship(back_populates="scholarships")
    source_record: Mapped[SourceRecord | None] = relationship()

    __table_args__ = (
        Index("ix_scholarships_course_id", "course_id"),
        Index("ix_scholarships_verification_status", "verification_status"),
    )

    def __repr__(self) -> str:
        return f"<Scholarship(id={self.id}, name={self.name}, amount={self.amount} {self.currency})>"
