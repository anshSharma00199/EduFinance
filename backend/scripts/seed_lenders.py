import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_maker
from app.models.lender import Lender


async def seed_lenders(session: AsyncSession) -> None:
    lenders_data = [
        {
            "id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
            "name": "State Bank of India",
            "country": "India",
            "website_url": "https://www.sbi.co.in",
            "status": "active",
        },
        {
            "id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "name": "HDFC Bank",
            "country": "India",
            "website_url": "https://www.hdfcbank.com",
            "status": "active",
        },
        {
            "id": uuid.UUID("33333333-3333-3333-3333-333333333333"),
            "name": "ICICI Bank",
            "country": "India",
            "website_url": "https://www.icicibank.com",
            "status": "active",
        },
        {
            "id": uuid.UUID("44444444-4444-4444-4444-444444444444"),
            "name": "Axis Bank",
            "country": "India",
            "website_url": "https://www.axisbank.com",
            "status": "active",
        },
        {
            "id": uuid.UUID("55555555-5555-5555-5555-555555555555"),
            "name": "Punjab National Bank",
            "country": "India",
            "website_url": "https://www.pnbindia.in",
            "status": "active",
        },
    ]

    for lender_data in lenders_data:
        existing = await session.execute(
            select(Lender).where(Lender.name == lender_data["name"])
        )
        if existing.scalar_one_or_none():
            print(f"Lender {lender_data['name']} already exists, skipping")
            continue

        lender = Lender(**lender_data)
        session.add(lender)
        print(f"Added lender: {lender_data['name']}")

    await session.commit()
    print("Lenders seeded successfully")


async def main():
    async with async_session_maker() as session:
        await seed_lenders(session)


if __name__ == "__main__":
    asyncio.run(main())
