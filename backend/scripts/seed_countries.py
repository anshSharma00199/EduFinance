import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_maker
from app.models.country import Country


async def seed_countries(session: AsyncSession) -> None:
    countries_data = [
        {
            "id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
            "name": "United States of America",
            "iso_code": "USA",
            "currency_code": "USD",
        },
        {
            "id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "name": "India",
            "iso_code": "IND",
            "currency_code": "INR",
        },
    ]

    for country_data in countries_data:
        existing = await session.execute(
            select(Country).where(Country.iso_code == country_data["iso_code"])
        )
        if existing.scalar_one_or_none():
            print(f"Country {country_data['name']} already exists, skipping")
            continue

        country = Country(**country_data)
        session.add(country)
        print(f"Added country: {country_data['name']}")

    await session.commit()
    print("Countries seeded successfully")


async def main():
    async with async_session_maker() as session:
        await seed_countries(session)


if __name__ == "__main__":
    asyncio.run(main())
