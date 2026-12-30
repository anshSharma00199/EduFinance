import asyncio
import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_maker
from app.models.lender import Lender
from app.models.loan_product import LoanProduct
from app.models.loan_term import LoanTermVersion


async def seed_loan_products(session: AsyncSession) -> None:
    # Get lenders
    lender_result = await session.execute(select(Lender))
    lenders = {l.name: l for l in lender_result.scalars().all()}

    loan_products_data = [
        # SBI
        {
            "lender_name": "State Bank of India",
            "product": {
                "id": uuid.UUID("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"),
                "product_name": "SBI Student Loan Scheme",
                "currency": "INR",
                "min_loan_amount": Decimal("100000.0000"),
                "max_loan_amount": Decimal("15000000.0000"),
                "status": "active",
            },
            "terms": {
                "interest_rate_min": Decimal("9.15"),
                "interest_rate_max": Decimal("11.15"),
                "interest_type": "floating",
                "fixed_or_floating": "floating",
                "processing_fee": Decimal("10000.0000"),
                "collateral_requirement": "Required for loans above 7.5 lakhs",
                "moratorium_months": 12,
                "repayment_tenure_months": 180,
                "interest_accrual_method": "simple",
                "capitalization_method": "at_moratorium_end",
                "effective_from": date(2024, 1, 1),
                "effective_until": None,
                "verification_status": "estimated",
            },
        },
        # HDFC
        {
            "lender_name": "HDFC Bank",
            "product": {
                "id": uuid.UUID("bbbbbbbb-cccc-dddd-eeee-ffffffffffff"),
                "product_name": "HDFC Education Loan",
                "currency": "INR",
                "min_loan_amount": Decimal("100000.0000"),
                "max_loan_amount": Decimal("20000000.0000"),
                "status": "active",
            },
            "terms": {
                "interest_rate_min": Decimal("9.50"),
                "interest_rate_max": Decimal("13.50"),
                "interest_type": "floating",
                "fixed_or_floating": "floating",
                "processing_fee": Decimal("15000.0000"),
                "collateral_requirement": "Required for loans above 7.5 lakhs",
                "moratorium_months": 12,
                "repayment_tenure_months": 180,
                "interest_accrual_method": "simple",
                "capitalization_method": "at_moratorium_end",
                "effective_from": date(2024, 1, 1),
                "effective_until": None,
                "verification_status": "estimated",
            },
        },
        # ICICI
        {
            "lender_name": "ICICI Bank",
            "product": {
                "id": uuid.UUID("cccccccc-dddd-eeee-ffff-000000000000"),
                "product_name": "ICICI Bank Education Loan",
                "currency": "INR",
                "min_loan_amount": Decimal("50000.0000"),
                "max_loan_amount": Decimal("10000000.0000"),
                "status": "active",
            },
            "terms": {
                "interest_rate_min": Decimal("9.85"),
                "interest_rate_max": Decimal("12.75"),
                "interest_type": "floating",
                "fixed_or_floating": "floating",
                "processing_fee": Decimal("10000.0000"),
                "collateral_requirement": "Required for loans above 7.5 lakhs",
                "moratorium_months": 6,
                "repayment_tenure_months": 120,
                "interest_accrual_method": "simple",
                "capitalization_method": "at_moratorium_end",
                "effective_from": date(2024, 1, 1),
                "effective_until": None,
                "verification_status": "estimated",
            },
        },
        # Axis Bank
        {
            "lender_name": "Axis Bank",
            "product": {
                "id": uuid.UUID("dddddddd-eeee-ffff-0000-111111111111"),
                "product_name": "Axis Bank Education Loan",
                "currency": "INR",
                "min_loan_amount": Decimal("50000.0000"),
                "max_loan_amount": Decimal("7500000.0000"),
                "status": "active",
            },
            "terms": {
                "interest_rate_min": Decimal("10.25"),
                "interest_rate_max": Decimal("14.00"),
                "interest_type": "floating",
                "fixed_or_floating": "floating",
                "processing_fee": Decimal("15000.0000"),
                "collateral_requirement": "Required for loans above 7.5 lakhs",
                "moratorium_months": 12,
                "repayment_tenure_months": 180,
                "interest_accrual_method": "simple",
                "capitalization_method": "at_moratorium_end",
                "effective_from": date(2024, 1, 1),
                "effective_until": None,
                "verification_status": "estimated",
            },
        },
        # PNB
        {
            "lender_name": "Punjab National Bank",
            "product": {
                "id": uuid.UUID("eeeeeeee-ffff-0000-1111-222222222222"),
                "product_name": "PNB Udaan Education Loan",
                "currency": "INR",
                "min_loan_amount": Decimal("100000.0000"),
                "max_loan_amount": Decimal("10000000.0000"),
                "status": "active",
            },
            "terms": {
                "interest_rate_min": Decimal("9.25"),
                "interest_rate_max": Decimal("11.75"),
                "interest_type": "floating",
                "fixed_or_floating": "floating",
                "processing_fee": Decimal("5000.0000"),
                "collateral_requirement": "Required for loans above 7.5 lakhs",
                "moratorium_months": 12,
                "repayment_tenure_months": 180,
                "interest_accrual_method": "simple",
                "capitalization_method": "at_moratorium_end",
                "effective_from": date(2024, 1, 1),
                "effective_until": None,
                "verification_status": "estimated",
            },
        },
    ]

    for lp_data in loan_products_data:
        lender = lenders.get(lp_data["lender_name"])
        if not lender:
            print(f"Lender {lp_data['lender_name']} not found, skipping")
            continue

        # Check if product exists
        existing = await session.execute(
            select(LoanProduct).where(LoanProduct.id == lp_data["product"]["id"])
        )
        if existing.scalar_one_or_none():
            print(f"Loan product {lp_data['product']['product_name']} already exists, skipping")
            continue

        product_data = lp_data["product"].copy()
        product_data["lender_id"] = lender.id
        product = LoanProduct(**product_data)
        session.add(product)
        print(f"Added loan product: {product_data['product_name']}")

        # Add terms
        terms_data = lp_data["terms"].copy()
        terms_data["loan_product_id"] = product.id
        terms = LoanTermVersion(**terms_data)
        session.add(terms)
        print(f"  Added terms for {product_data['product_name']}")

    await session.commit()
    print("Loan products seeded successfully")


async def main():
    async with async_session_maker() as session:
        await seed_loan_products(session)


if __name__ == "__main__":
    asyncio.run(main())
