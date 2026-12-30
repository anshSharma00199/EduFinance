import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import async_session_maker
from scripts.seed_countries import seed_countries
from scripts.seed_courses import seed_courses
from scripts.seed_lenders import seed_lenders
from scripts.seed_living_costs import seed_living_costs
from scripts.seed_loan_products import seed_loan_products
from scripts.seed_sources import seed_sources
from scripts.seed_universities import seed_universities


async def main():
    print("Starting database seeding...")
    print("=" * 50)

    async with async_session_maker() as session:
        print("\n1. Seeding countries...")
        await seed_countries(session)

        print("\n2. Seeding universities...")
        await seed_universities(session)

        print("\n3. Seeding courses...")
        await seed_courses(session)

        print("\n4. Seeding living costs...")
        await seed_living_costs(session)

        print("\n5. Seeding lenders...")
        await seed_lenders(session)

        print("\n6. Seeding loan products...")
        await seed_loan_products(session)

        print("\n7. Seeding data sources...")
        await seed_sources(session)

    print("\n" + "=" * 50)
    print("All seeding completed successfully!")


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.run(main(), loop_factory=lambda: asyncio.SelectorEventLoop())
    else:
        asyncio.run(main())
