from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.financial_plan import FinancialPlan


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    financial_plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("financial_plans.id"), nullable=False)
    report_version: Mapped[str] = mapped_column(String(20), nullable=False)
    report_storage_key: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    financial_plan: Mapped[FinancialPlan] = relationship(back_populates="reports")

    __table_args__ = (
        Index("ix_reports_plan_id", "financial_plan_id"),
        Index("ix_reports_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Report(id={self.id}, plan_id={self.financial_plan_id}, version={self.report_version})>"
