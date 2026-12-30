from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.loan_product import LoanProduct
from app.schemas.loans import (
    LenderSummary,
    LoanProductDetailResponse,
    LoanProductItem,
    LoanProductListResponse,
    LoanTermSchema,
    PaginationParams,
)

router = APIRouter()


def active_term(product: LoanProduct) -> LoanTermSchema | None:
    today = date.today()
    term = max(
        (
            t
            for t in product.terms
            if t.effective_from <= today
            and (t.effective_until is None or today <= t.effective_until)
            and t.verification_status in {"verified", "estimated"}
        ),
        key=lambda t: (t.effective_from, t.id),
        default=None,
    )
    if term is None:
        return None
    result = LoanTermSchema.model_validate(term)
    if not term.source_record_id:
        result.verification_status = "estimated"
    return result


@router.get("/loans/products", response_model=LoanProductListResponse)
async def list_loan_products(
    amount: Decimal | None = Query(
        None, ge=0, max_digits=18, decimal_places=4, description="Loan amount to filter by"
    ),
    currency: str | None = Query(None, description="Currency filter"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> LoanProductListResponse:
    query = select(LoanProduct).where(LoanProduct.status == "active")

    if amount is not None:
        query = query.where(
            and_(
                LoanProduct.min_loan_amount <= amount,
                LoanProduct.max_loan_amount >= amount,
            )
        )
    if currency:
        query = query.where(LoanProduct.currency == currency)

    query = query.options(
        selectinload(LoanProduct.lender), selectinload(LoanProduct.terms)
    ).order_by(LoanProduct.product_name)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    products = result.scalars().all()

    items = []
    for p in products:
        latest_term = active_term(p)
        items.append(
            LoanProductItem(
                id=p.id,
                lender_id=p.lender_id,
                product_name=p.product_name,
                currency=p.currency,
                min_loan_amount=p.min_loan_amount,
                max_loan_amount=p.max_loan_amount,
                status=p.status,
                lender=LenderSummary.model_validate(p.lender),
                latest_term=latest_term,
            )
        )

    return LoanProductListResponse(
        items=items,
        pagination=PaginationParams(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=(total + page_size - 1) // page_size,
        ),
    )


@router.get("/loans/products/{product_id}", response_model=LoanProductDetailResponse)
async def get_loan_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> LoanProductDetailResponse:
    result = await db.execute(
        select(LoanProduct)
        .options(selectinload(LoanProduct.lender), selectinload(LoanProduct.terms))
        .where(LoanProduct.id == product_id, LoanProduct.status == "active")
    )
    product = result.scalar_one_or_none()

    if not product:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Loan Product", product_id)

    latest_term = active_term(product)
    return LoanProductDetailResponse(
        id=product.id,
        lender_id=product.lender_id,
        product_name=product.product_name,
        currency=product.currency,
        min_loan_amount=product.min_loan_amount,
        max_loan_amount=product.max_loan_amount,
        status=product.status,
        created_at=product.created_at,
        updated_at=product.updated_at,
        lender=LenderSummary.model_validate(product.lender),
        latest_term=LoanTermSchema.model_validate(latest_term) if latest_term else None,
    )
