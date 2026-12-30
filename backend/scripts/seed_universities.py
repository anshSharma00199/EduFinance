import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_maker
from app.models.country import Country
from app.models.university import University


async def seed_universities(session: AsyncSession) -> None:
    # Get USA country
    usa_result = await session.execute(
        select(Country).where(Country.iso_code == "USA")
    )
    usa = usa_result.scalar_one_or_none()
    if not usa:
        print("USA country not found, skipping universities")
        return

    universities_data = [
        {
            "id": uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"),
            "country_id": usa.id,
            "name": "Massachusetts Institute of Technology",
            "slug": "mit",
            "city": "Cambridge",
            "website_url": "https://mit.edu",
            "description": "World-renowned research university in Cambridge, Massachusetts.",
            "status": "active",
        },
        {
            "id": uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"),
            "country_id": usa.id,
            "name": "Stanford University",
            "slug": "stanford",
            "city": "Stanford",
            "website_url": "https://stanford.edu",
            "description": "Leading research university in Stanford, California.",
            "status": "active",
        },
        {
            "id": uuid.UUID("cccccccc-cccc-cccc-cccc-cccccccccccc"),
            "country_id": usa.id,
            "name": "University of California, Berkeley",
            "slug": "uc-berkeley",
            "city": "Berkeley",
            "website_url": "https://berkeley.edu",
            "description": "Premier public research university in Berkeley, California.",
            "status": "active",
        },
        {
            "id": uuid.UUID("dddddddd-dddd-dddd-dddd-dddddddddddd"),
            "country_id": usa.id,
            "name": "Carnegie Mellon University",
            "slug": "cmu",
            "city": "Pittsburgh",
            "website_url": "https://cmu.edu",
            "description": "Top-ranked university for computer science and engineering in Pittsburgh, Pennsylvania.",
            "status": "active",
        },
        {
            "id": uuid.UUID("eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee"),
            "country_id": usa.id,
            "name": "Georgia Institute of Technology",
            "slug": "georgia-tech",
            "city": "Atlanta",
            "website_url": "https://gatech.edu",
            "description": "Leading technology-focused public research university in Atlanta, Georgia.",
            "status": "active",
        },
        {
            "id": uuid.UUID("ffffffff-ffff-ffff-ffff-ffffffffffff"),
            "country_id": usa.id,
            "name": "University of Illinois Urbana-Champaign",
            "slug": "uiuc",
            "city": "Urbana-Champaign",
            "website_url": "https://illinois.edu",
            "description": "Flagship public university in Urbana-Champaign, Illinois.",
            "status": "active",
        },
        {
            "id": uuid.UUID("11111111-2222-3333-4444-555555555555"),
            "country_id": usa.id,
            "name": "University of Texas at Austin",
            "slug": "ut-austin",
            "city": "Austin",
            "website_url": "https://utexas.edu",
            "description": "Major public research university in Austin, Texas.",
            "status": "active",
        },
        {
            "id": uuid.UUID("22222222-3333-4444-5555-666666666666"),
            "country_id": usa.id,
            "name": "Purdue University",
            "slug": "purdue",
            "city": "West Lafayette",
            "website_url": "https://purdue.edu",
            "description": "Public research university in West Lafayette, Indiana.",
            "status": "active",
        },
        {
            "id": uuid.UUID("33333333-4444-5555-6666-777777777777"),
            "country_id": usa.id,
            "name": "University of Michigan",
            "slug": "umich",
            "city": "Ann Arbor",
            "website_url": "https://umich.edu",
            "description": "Top public research university in Ann Arbor, Michigan.",
            "status": "active",
        },
        {
            "id": uuid.UUID("44444444-5555-6666-7777-888888888888"),
            "country_id": usa.id,
            "name": "Texas A&M University",
            "slug": "tamu",
            "city": "College Station",
            "website_url": "https://tamu.edu",
            "description": "Large public university in College Station, Texas.",
            "status": "active",
        },
    ]

    for uni_data in universities_data:
        existing = await session.execute(
            select(University).where(University.slug == uni_data["slug"])
        )
        if existing.scalar_one_or_none():
            print(f"University {uni_data['name']} already exists, skipping")
            continue

        university = University(**uni_data)
        session.add(university)
        print(f"Added university: {uni_data['name']}")

    await session.commit()
    print("Universities seeded successfully")


async def main():
    async with async_session_maker() as session:
        await seed_universities(session)


if __name__ == "__main__":
    asyncio.run(main())
