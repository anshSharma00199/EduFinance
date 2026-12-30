import asyncio
import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_maker
from app.models.country import Country
from app.models.living_cost import LivingCostRecord


async def seed_living_costs(session: AsyncSession) -> None:
    # Get USA country
    usa_result = await session.execute(
        select(Country).where(Country.iso_code == "USA")
    )
    usa = usa_result.scalar_one_or_none()
    if not usa:
        print("USA country not found, skipping living costs")
        return

    effective_from = date(2024, 1, 1)
    effective_until = date(2025, 12, 31)

    living_costs_data = [
        # Cambridge, MA (MIT)
        {"city": "Cambridge", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1800.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("1500.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("2800.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # Stanford, CA
        {"city": "Stanford", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1600.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("1400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("2600.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # Berkeley, CA
        {"city": "Berkeley", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("2200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("80.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("130.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # Pittsburgh, PA (CMU)
        {"city": "Pittsburgh", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("800.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # Atlanta, GA (Georgia Tech)
        {"city": "Atlanta", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("900.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1600.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("120.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("140.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # Urbana-Champaign, IL (UIUC)
        {"city": "Urbana-Champaign", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1000.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("700.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("300.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("60.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("120.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # Austin, TX (UT Austin)
        {"city": "Austin", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("950.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1700.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("80.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("130.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # West Lafayette, IN (Purdue)
        {"city": "West Lafayette", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("900.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("650.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("300.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("50.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("110.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # Ann Arbor, MI (UMich)
        {"city": "Ann Arbor", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("850.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1500.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("70.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("130.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},

        # College Station, TX (Texas A&M)
        {"city": "College Station", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("950.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("700.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("300.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("60.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("120.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
    ]

    for lc_data in living_costs_data:
        record = LivingCostRecord(
            id=uuid.uuid4(),
            country_id=usa.id,
            effective_from=effective_from,
            effective_until=effective_until,
            source_record_id=None,
            verification_status="estimated",
            **lc_data,
        )
        session.add(record)

    await session.commit()
    print("Living costs seeded successfully")


async def main():
    async with async_session_maker() as session:
        await seed_living_costs(session)


if __name__ == "__main__":
    asyncio.run(main())
