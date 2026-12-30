from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.country import Country
    from app.models.source_record import SourceRecord


class LivingCostRecord(Base):
    __tablename__ = "living_cost_records"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    country_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("countries.id"), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    expense_category: Mapped[str] = mapped_column(String(50), nullable=False)
    accommodation_type: Mapped[str] = mapped_column(String(50), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    billing_period: Mapped[str] = mapped_column(String(20), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_until: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_record_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("source_records.id"), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False, default="unverified", server_default="unverified")

    country: Mapped[Country] = relationship(back_populates="living_costs")
    source_record: Mapped[SourceRecord | None] = relationship()

    __table_args__ = (
        Index("ix_living_cost_records_country_id", "country_id"),
        Index("ix_living_cost_records_city", "city"),
        Index("ix_living_cost_records_expense_category", "expense_category"),
        Index("ix_living_cost_records_verification_status", "verification_status"),
        Index("ix_living_cost_records_effective_dates", "effective_from", "effective_until"),
        CheckConstraint("amount > 0", name="ck_living_cost_amount_positive"),
        CheckConstraint("effective_until IS NULL OR effective_until >= effective_from", name="ck_living_cost_date_range"),
    )

    def __repr__(self) -> str:
        return f"<LivingCostRecord(id={self.id}, city={self.city}, category={self.expense_category}, amount={self.amount} {self.currency})>"
