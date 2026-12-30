from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.course import Course
    from app.models.financial_scenario import FinancialScenario
    from app.models.report import Report


class FinancialPlan(Base):
    __tablename__ = "financial_plans"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    anonymous_plan_token: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id"), nullable=False)
    destination_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    display_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    duration_months: Mapped[int] = mapped_column(nullable=False)
    savings: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False, default=0,server_default="0")
    family_contribution: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False, default=0,server_default="0")
    confirmed_scholarship: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False, default=0,server_default="0")
    expected_loan_amount: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False, default=0,server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    course: Mapped[Course] = relationship()
    scenarios: Mapped[list[FinancialScenario]] = relationship(back_populates="financial_plan", cascade="all, delete-orphan")
    reports: Mapped[list[Report]] = relationship(back_populates="financial_plan", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_financial_plans_anonymous_token", "anonymous_plan_token"),
        Index("ix_financial_plans_course_id", "course_id"),
    )

    def __repr__(self) -> str:
        return f"<FinancialPlan(id={self.id}, token={self.anonymous_plan_token[:8]}...)>"
