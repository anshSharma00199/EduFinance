from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.course import Course
    from app.models.source_record import SourceRecord


class TuitionRecord(Base):
    __tablename__ = "tuition_records"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id"), nullable=False)
    academic_year: Mapped[str] = mapped_column(String(20), nullable=False)
    fee_category: Mapped[str] = mapped_column(String(50), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    billing_period: Mapped[str] = mapped_column(String(20), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_until: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_record_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("source_records.id"), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False, default="unverified", server_default="unverified")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    course: Mapped[Course] = relationship(back_populates="tuition_records")
    source_record: Mapped[SourceRecord | None] = relationship()

    __table_args__ = (
        Index("ix_tuition_records_course_id", "course_id"),
        Index("ix_tuition_records_academic_year", "academic_year"),
        Index("ix_tuition_records_verification_status", "verification_status"),
        Index("ix_tuition_records_effective_dates", "effective_from", "effective_until"),
        CheckConstraint("amount > 0", name="ck_tuition_amount_positive"),
        CheckConstraint("effective_until IS NULL OR effective_until >= effective_from", name="ck_tuition_date_range"),
    )

    def __repr__(self) -> str:
        return f"<TuitionRecord(id={self.id}, course_id={self.course_id}, amount={self.amount} {self.currency})>"
