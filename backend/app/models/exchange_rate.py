from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Index, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ExchangeRateSnapshot(Base):
    __tablename__ = "exchange_rate_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    base_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    quote_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    exchange_rate: Mapped[Decimal] = mapped_column(Numeric(20, 10), nullable=False)
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_exchange_rate_snapshots_currencies", "base_currency", "quote_currency"),
        Index("ix_exchange_rate_snapshots_observed_at", "observed_at"),
        Index("ix_exchange_rate_snapshots_provider", "provider"),
        UniqueConstraint("base_currency", "quote_currency", "provider", "observed_at", name="uq_exchange_rate_snapshot"),
        CheckConstraint("exchange_rate > 0", name="ck_exchange_rate_positive"),
    )

    def __repr__(self) -> str:
        return f"<ExchangeRateSnapshot({self.base_currency}/{self.quote_currency}={self.exchange_rate} @ {self.observed_at})>"
