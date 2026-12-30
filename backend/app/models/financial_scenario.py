from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, DateTime, ForeignKey, Index, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.financial_plan import FinancialPlan


class FinancialScenario(Base):
    __tablename__ = "financial_scenarios"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    financial_plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("financial_plans.id"), nullable=False)
    scenario_name: Mapped[str] = mapped_column(String(50), nullable=False)
    assumptions: Mapped[dict] = mapped_column(JSON().with_variant(JSONB(),"postgresql"), nullable=False)
    results: Mapped[dict] = mapped_column(JSON().with_variant(JSONB(),"postgresql"), nullable=False)
    calculation_version: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    financial_plan: Mapped[FinancialPlan] = relationship(back_populates="scenarios")

    __table_args__ = (
        Index("ix_financial_scenarios_plan_id", "financial_plan_id"),
        Index("ix_financial_scenarios_name", "scenario_name"),
    )

    def __repr__(self) -> str:
        return f"<FinancialScenario(id={self.id}, plan_id={self.financial_plan_id}, name={self.scenario_name})>"
