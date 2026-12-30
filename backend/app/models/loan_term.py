from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.loan_product import LoanProduct
    from app.models.source_record import SourceRecord


class LoanTermVersion(Base):
    __tablename__ = "loan_term_versions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=func.gen_random_uuid())
    loan_product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("loan_products.id"), nullable=False)
    interest_rate_min: Mapped[Decimal] = mapped_column(Numeric(9, 6), nullable=False)
    interest_rate_max: Mapped[Decimal] = mapped_column(Numeric(9, 6), nullable=False)
    interest_type: Mapped[str] = mapped_column(String(20), nullable=False)
    fixed_or_floating: Mapped[str] = mapped_column(String(20), nullable=False)
    processing_fee: Mapped[Decimal] = mapped_column(Numeric(19, 4), nullable=False)
    collateral_requirement: Mapped[str | None] = mapped_column(String(200), nullable=True)
    moratorium_months: Mapped[int] = mapped_column(nullable=False)
    repayment_tenure_months: Mapped[int] = mapped_column(nullable=False)
    interest_accrual_method: Mapped[str] = mapped_column(String(30), nullable=False)
    capitalization_method: Mapped[str] = mapped_column(String(30), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_until: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_record_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("source_records.id"), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False, default="unverified", server_default="unverified")

    loan_product: Mapped[LoanProduct] = relationship(back_populates="terms")
    source_record: Mapped[SourceRecord | None] = relationship()

    __table_args__ = (
        Index("ix_loan_term_versions_loan_product_id", "loan_product_id"),
        Index("ix_loan_term_versions_effective_dates", "effective_from", "effective_until"),
        Index("ix_loan_term_versions_verification_status", "verification_status"),
        CheckConstraint("interest_rate_min >= 0", name="ck_loan_interest_min_non_negative"),
        CheckConstraint("interest_rate_max >= interest_rate_min", name="ck_loan_interest_max_gte_min"),
        CheckConstraint("processing_fee >= 0", name="ck_loan_processing_fee_non_negative"),
        CheckConstraint("moratorium_months >= 0", name="ck_loan_moratorium_non_negative"),
        CheckConstraint("repayment_tenure_months > 0", name="ck_loan_tenure_positive"),
        CheckConstraint("effective_until IS NULL OR effective_until >= effective_from", name="ck_loan_term_date_range"),
    )

    def __repr__(self) -> str:
        return f"<LoanTermVersion(id={self.id}, product_id={self.loan_product_id}, rate={self.interest_rate_min}-{self.interest_rate_max}%)>"
