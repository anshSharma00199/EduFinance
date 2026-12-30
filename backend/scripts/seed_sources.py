import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_maker
from app.models.data_source import DataSource


async def seed_sources(session: AsyncSession) -> None:
    sources_data = [
        {
            "id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
            "source_name": "MIT Official Tuition Page",
            "source_type": "university_official",
            "source_url": "https://studentfinancialservices.mit.edu/tuition-and-fees",
            "publisher": "Massachusetts Institute of Technology",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "source_name": "Stanford University Tuition",
            "source_type": "university_official",
            "source_url": "https://studentaffairs.stanford.edu/tuition",
            "publisher": "Stanford University",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("33333333-3333-3333-3333-333333333333"),
            "source_name": "UC Berkeley Tuition and Fees",
            "source_type": "university_official",
            "source_url": "https://registrar.berkeley.edu/tuition-fees",
            "publisher": "University of California, Berkeley",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("44444444-4444-4444-4444-444444444444"),
            "source_name": "CMU Tuition Rates",
            "source_type": "university_official",
            "source_url": "https://www.cmu.edu/hub/tuition.html",
            "publisher": "Carnegie Mellon University",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("55555555-5555-5555-5555-555555555555"),
            "source_name": "Georgia Tech Tuition",
            "source_type": "university_official",
            "source_url": "https://www.bursar.gatech.edu/tuition-fees",
            "publisher": "Georgia Institute of Technology",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("66666666-6666-6666-6666-666666666666"),
            "source_name": "UIUC Tuition",
            "source_type": "university_official",
            "source_url": "https://registrar.illinois.edu/tuition-fees",
            "publisher": "University of Illinois Urbana-Champaign",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("77777777-7777-7777-7777-777777777777"),
            "source_name": "UT Austin Tuition",
            "source_type": "university_official",
            "source_url": "https://tuition.utexas.edu/",
            "publisher": "University of Texas at Austin",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("88888888-8888-8888-8888-888888888888"),
            "source_name": "Purdue Tuition",
            "source_type": "university_official",
            "source_url": "https://www.purdue.edu/bursar/tuition/",
            "publisher": "Purdue University",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("99999999-9999-9999-9999-999999999999"),
            "source_name": "UMich Tuition",
            "source_type": "university_official",
            "source_url": "https://ro.umich.edu/tuition-residency/tuition-fees",
            "publisher": "University of Michigan",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"),
            "source_name": "Texas A&M Tuition",
            "source_type": "university_official",
            "source_url": "https://studentbusiness.tamu.edu/tuition/",
            "publisher": "Texas A&M University",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"),
            "source_name": "SBI Education Loan Page",
            "source_type": "lender_official",
            "source_url": "https://www.sbi.co.in/web/personal-banking/loans/education-loan",
            "publisher": "State Bank of India",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("cccccccc-cccc-cccc-cccc-cccccccccccc"),
            "source_name": "HDFC Education Loan Page",
            "source_type": "lender_official",
            "source_url": "https://www.hdfcbank.com/personal/borrow/education-loan",
            "publisher": "HDFC Bank",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("dddddddd-dddd-dddd-dddd-dddddddddddd"),
            "source_name": "ICICI Education Loan Page",
            "source_type": "lender_official",
            "source_url": "https://www.icicibank.com/personal-banking/loans/education-loan",
            "publisher": "ICICI Bank",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee"),
            "source_name": "Axis Bank Education Loan Page",
            "source_type": "lender_official",
            "source_url": "https://www.axisbank.com/retail/loans/education-loan",
            "publisher": "Axis Bank",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("ffffffff-ffff-ffff-ffff-ffffffffffff"),
            "source_name": "PNB Education Loan Page",
            "source_type": "lender_official",
            "source_url": "https://www.pnbindia.in/education-loan.html",
            "publisher": "Punjab National Bank",
            "trust_level": "official",
        },
        {
            "id": uuid.UUID("11111111-2222-3333-4444-555555555555"),
            "source_name": "Numbeo Cost of Living",
            "source_type": "third_party",
            "source_url": "https://www.numbeo.com/cost-of-living/",
            "publisher": "Numbeo",
            "trust_level": "estimated",
        },
    ]

    for source_data in sources_data:
        existing = await session.execute(
            select(DataSource).where(DataSource.source_url == source_data["source_url"])
        )
        if existing.scalar_one_or_none():
            print(f"Source {source_data['source_name']} already exists, skipping")
            continue

        source = DataSource(**source_data)
        session.add(source)
        print(f"Added source: {source_data['source_name']}")

    await session.commit()
    print("Sources seeded successfully")


async def main():
    async with async_session_maker() as session:
        await seed_sources(session)


if __name__ == "__main__":
    asyncio.run(main())
