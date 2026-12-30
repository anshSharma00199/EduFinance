from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.lender import Lender
    from app.models.loan_term import LoanTermVersion


class LoanProduct(Base):
    __tablename__ = "loan_products"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    lender_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("lenders.id"), nullable=False)
    product_name: Mapped[str] = mapped_column(String(200), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    min_loan_amount: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False)
    max_loan_amount: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active", server_default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    lender: Mapped[Lender] = relationship(back_populates="loan_products")
    terms: Mapped[list[LoanTermVersion]] = relationship(back_populates="loan_product", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_loan_products_lender_id", "lender_id"),
        Index("ix_loan_products_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<LoanProduct(id={self.id}, name={self.product_name}, lender_id={self.lender_id})>"
