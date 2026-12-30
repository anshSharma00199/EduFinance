import asyncio
import uuid
from datetime import date, datetime
from decimal import Decimal

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.config import Settings
from app.core.database import Base, get_db
from app.main import app
from app.models import (
    Country,
    Course,
    DataSource,
    Lender,
    LivingCostRecord,
    LoanProduct,
    LoanTermVersion,
    SourceRecord,
    TuitionRecord,
    University,
)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def test_session(test_engine):
    async_session = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        await seed_test_data(session)
        yield session


@pytest.fixture
def test_settings():
    return Settings(
        APP_ENV="test",
        DEBUG=True,
        DATABASE_URL="sqlite+aiosqlite:///:memory:",
        FX_API_KEY="",
        FX_API_BASE_URL="",
    )


@pytest.fixture
async def async_client(test_engine, test_session):
    """Create an async test client with the test database."""

    async_session = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with async_session() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


async def seed_test_data(session):
    """Seed the test database with test data."""
    # Check if data already exists
    existing_countries = await session.execute(select(Country))
    if existing_countries.scalars().first():
        return  # Data already seeded

    # Countries
    usa = Country(
        id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
        name="United States of America",
        iso_code="USA",
        currency_code="USD",
    )
    india = Country(
        id=uuid.UUID("22222222-2222-2222-2222-222222222222"),
        name="India",
        iso_code="IND",
        currency_code="INR",
    )
    session.add_all([usa, india])
    await session.flush()

    # Universities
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

    universities = [University(**data) for data in universities_data]
    session.add_all(universities)
    await session.flush()

    # Courses
    courses_data = [
        {"id": uuid.UUID("a1a1a1a1-a1a1-a1a1-a1a1-a1a1a1a1a1a1"), "university_id": universities[0].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("a2a2a2a2-a2a2-a2a2-a2a2-a2a2a2a2a2a2"), "university_id": universities[0].id, "name": "Master of Engineering in Electrical Engineering", "slug": "meng-electrical-engineering", "degree_type": "Master of Engineering (MEng)", "field_of_study": "Electrical Engineering", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("b1b1b1b1-b1b1-b1b1-b1b1-b1b1b1b1b1b1"), "university_id": universities[1].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("b2b2b2b2-b2b2-b2b2-b2b2-b2b2b2b2b2b2"), "university_id": universities[1].id, "name": "Master of Business Administration", "slug": "mba", "degree_type": "Master of Business Administration (MBA)", "field_of_study": "Business Administration", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("c1c1c1c1-c1c1-c1c1-c1c1-c1c1c1c1c1c1"), "university_id": universities[2].id, "name": "Master of Science in Data Science", "slug": "ms-data-science", "degree_type": "Master of Science (MS)", "field_of_study": "Data Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("c2c2c2c2-c2c2-c2c2-c2c2-c2c2c2c2c2c2"), "university_id": universities[2].id, "name": "Master of Engineering in Mechanical Engineering", "slug": "meng-mechanical-engineering", "degree_type": "Master of Engineering (MEng)", "field_of_study": "Mechanical Engineering", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("d1d1d1d1-d1d1-d1d1-d1d1-d1d1d1d1d1d1"), "university_id": universities[3].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("d2d2d2d2-d2d2-d2d2-d2d2-d2d2d2d2d2d2"), "university_id": universities[3].id, "name": "Master of Science in Artificial Intelligence", "slug": "ms-artificial-intelligence", "degree_type": "Master of Science (MS)", "field_of_study": "Artificial Intelligence", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("e1e1e1e1-e1e1-e1e1-e1e1-e1e1e1e1e1e1"), "university_id": universities[4].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("e2e2e2e2-e2e2-e2e2-e2e2-e2e2e2e2e2e2"), "university_id": universities[4].id, "name": "Master of Science in Electrical Engineering", "slug": "ms-electrical-engineering", "degree_type": "Master of Science (MS)", "field_of_study": "Electrical Engineering", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("f1f1f1f1-f1f1-f1f1-f1f1-f1f1f1f1f1f1"), "university_id": universities[5].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("f2f2f2f2-f2f2-f2f2-f2f2-f2f2f2f2f2f2"), "university_id": universities[5].id, "name": "Master of Engineering in Civil Engineering", "slug": "meng-civil-engineering", "degree_type": "Master of Engineering (MEng)", "field_of_study": "Civil Engineering", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("1a1a1a1a-1a1a-1a1a-1a1a-1a1a1a1a1a1a"), "university_id": universities[6].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("2b2b2b2b-2b2b-2b2b-2b2b-2b2b2b2b2b2b"), "university_id": universities[7].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("3c3c3c3c-3c3c-3c3c-3c3c-3c3c3c3c3c3c"), "university_id": universities[8].id, "name": "Master of Science in Computer Science", "slug": "ms-computer-science", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Science", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
        {"id": uuid.UUID("4d4d4d4d-4d4d-4d4d-4d4d-4d4d4d4d4d4d"), "university_id": universities[9].id, "name": "Master of Science in Computer Engineering", "slug": "ms-computer-engineering", "degree_type": "Master of Science (MS)", "field_of_study": "Computer Engineering", "duration_months": 24, "study_mode": "full_time", "currency_code": "USD", "status": "active"},
    ]

    courses = [Course(**data) for data in courses_data]
    session.add_all(courses)
    await session.flush()

    # Tuition records
    tuition_records = []
    courses_result = await session.execute(select(Course))
    courses = courses_result.scalars().all()
    for course in courses:
        tuition_records.append(TuitionRecord(
            id=uuid.uuid4(),
            course_id=course.id,
            academic_year="2024-25",
            fee_category="tuition",
            amount=Decimal("50000.0000"),
            currency="USD",
            billing_period="annual",
            effective_from=date(2024, 1, 1),
            effective_until=date(2025, 12, 31),
            verification_status="verified",
        ))
    session.add_all(tuition_records)

    # Living cost records
    effective_from = date(2024, 1, 1)
    effective_until = date(2025, 12, 31)
    living_costs_data = [
        {"city": "Cambridge", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1800.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("1500.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("2800.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Cambridge", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1600.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("1400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("2600.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Stanford", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("2200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("80.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("130.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Berkeley", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("800.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1400.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Pittsburgh", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("900.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1600.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("120.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("140.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Atlanta", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1000.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("700.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("300.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("60.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("120.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Urbana-Champaign", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("950.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1700.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("80.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("130.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Austin", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("900.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("650.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("300.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("50.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("110.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "West Lafayette", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("1100.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("850.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1500.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("350.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("70.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("130.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("180.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "Ann Arbor", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "accommodation", "accommodation_type": "on_campus", "amount": Decimal("950.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "accommodation", "accommodation_type": "off_campus_shared", "amount": Decimal("700.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "accommodation", "accommodation_type": "off_campus_private", "amount": Decimal("1200.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "food", "accommodation_type": "shared", "amount": Decimal("300.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "transport", "accommodation_type": "shared", "amount": Decimal("60.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "utilities", "accommodation_type": "shared", "amount": Decimal("120.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "personal", "accommodation_type": "shared", "amount": Decimal("150.0000"), "currency": "USD", "billing_period": "monthly"},
        {"city": "College Station", "expense_category": "healthcare", "accommodation_type": "shared", "amount": Decimal("200.0000"), "currency": "USD", "billing_period": "monthly"},
    ]

    living_costs = []
    for lc_data in living_costs_data:
        record = LivingCostRecord(
            id=uuid.uuid4(),
            country_id=usa.id,
            effective_from=date(2024, 1, 1),
            effective_until=date(2025, 12, 31),
            source_record_id=None,
            verification_status="estimated",
            **lc_data,
        )
        session.add(record)

    # Lenders
    lenders_data = [
        {"id": uuid.UUID("11111111-1111-1111-1111-111111111111"), "name": "State Bank of India", "country": "India", "website_url": "https://www.sbi.co.in", "status": "active"},
        {"id": uuid.UUID("22222222-2222-2222-2222-222222222222"), "name": "HDFC Bank", "country": "India", "website_url": "https://www.hdfcbank.com", "status": "active"},
        {"id": uuid.UUID("33333333-3333-3333-3333-333333333333"), "name": "ICICI Bank", "country": "India", "website_url": "https://www.icicibank.com", "status": "active"},
        {"id": uuid.UUID("44444444-4444-4444-4444-444444444444"), "name": "Axis Bank", "country": "India", "website_url": "https://www.axisbank.com", "status": "active"},
        {"id": uuid.UUID("55555555-5555-5555-5555-555555555555"), "name": "Punjab National Bank", "country": "India", "website_url": "https://www.pnbindia.in", "status": "active"},
    ]

    lenders = [Lender(**data) for data in lenders_data]
    session.add_all(lenders)
    await session.flush()

    # Loan products
    lenders_result = await session.execute(select(Lender))
    lenders_dict = {l.name: l for l in lenders_result.scalars().all()}

    loan_products_data = [
        {
            "lender_name": "State Bank of India",
            "product": {"id": uuid.UUID("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"), "product_name": "SBI Student Loan Scheme", "currency": "INR", "min_loan_amount": Decimal("100000.0000"), "max_loan_amount": Decimal("15000000.0000"), "status": "active"},
            "terms": {"interest_rate_min": Decimal("9.15"), "interest_rate_max": Decimal("11.15"), "interest_type": "floating", "fixed_or_floating": "floating", "processing_fee": Decimal("10000.0000"), "collateral_requirement": "Required for loans above 7.5 lakhs", "moratorium_months": 12, "repayment_tenure_months": 180, "interest_accrual_method": "simple", "capitalization_method": "at_moratorium_end", "effective_from": date(2024, 1, 1), "effective_until": None, "verification_status": "verified"},
        },
        {
            "lender_name": "HDFC Bank",
            "product": {"id": uuid.UUID("bbbbbbbb-cccc-dddd-eeee-ffffffffffff"), "product_name": "HDFC Education Loan", "currency": "INR", "min_loan_amount": Decimal("100000.0000"), "max_loan_amount": Decimal("20000000.0000"), "status": "active"},
            "terms": {"interest_rate_min": Decimal("9.50"), "interest_rate_max": Decimal("13.50"), "interest_type": "floating", "fixed_or_floating": "floating", "processing_fee": Decimal("15000.0000"), "collateral_requirement": "Required for loans above 7.5 lakhs", "moratorium_months": 12, "repayment_tenure_months": 180, "interest_accrual_method": "simple", "capitalization_method": "at_moratorium_end", "effective_from": date(2024, 1, 1), "effective_until": None, "verification_status": "verified"},
        },
        {
            "lender_name": "ICICI Bank",
            "product": {"id": uuid.UUID("cccccccc-dddd-eeee-ffff-000000000000"), "product_name": "ICICI Bank Education Loan", "currency": "INR", "min_loan_amount": Decimal("50000.0000"), "max_loan_amount": Decimal("10000000.0000"), "status": "active"},
            "terms": {"interest_rate_min": Decimal("9.85"), "interest_rate_max": Decimal("12.75"), "interest_type": "floating", "fixed_or_floating": "floating", "processing_fee": Decimal("10000.0000"), "collateral_requirement": "Required for loans above 7.5 lakhs", "moratorium_months": 6, "repayment_tenure_months": 120, "interest_accrual_method": "simple", "capitalization_method": "at_moratorium_end", "effective_from": date(2024, 1, 1), "effective_until": None, "verification_status": "verified"},
        },
        {
            "lender_name": "Axis Bank",
            "product": {"id": uuid.UUID("dddddddd-eeee-ffff-0000-111111111111"), "product_name": "Axis Bank Education Loan", "currency": "INR", "min_loan_amount": Decimal("50000.0000"), "max_loan_amount": Decimal("7500000.0000"), "status": "active"},
            "terms": {"interest_rate_min": Decimal("10.25"), "interest_rate_max": Decimal("14.00"), "interest_type": "floating", "fixed_or_floating": "floating", "processing_fee": Decimal("15000.0000"), "collateral_requirement": "Required for loans above 7.5 lakhs", "moratorium_months": 12, "repayment_tenure_months": 180, "interest_accrual_method": "simple", "capitalization_method": "at_moratorium_end", "effective_from": date(2024, 1, 1), "effective_until": None, "verification_status": "verified"},
        },
        {
            "lender_name": "Punjab National Bank",
            "product": {"id": uuid.UUID("eeeeeeee-ffff-0000-1111-222222222222"), "product_name": "PNB Udaan Education Loan", "currency": "INR", "min_loan_amount": Decimal("100000.0000"), "max_loan_amount": Decimal("10000000.0000"), "status": "active"},
            "terms": {"interest_rate_min": Decimal("9.25"), "interest_rate_max": Decimal("11.75"), "interest_type": "floating", "fixed_or_floating": "floating", "processing_fee": Decimal("5000.0000"), "collateral_requirement": "Required for loans above 7.5 lakhs", "moratorium_months": 12, "repayment_tenure_months": 180, "interest_accrual_method": "simple", "capitalization_method": "at_moratorium_end", "effective_from": date(2024, 1, 1), "effective_until": None, "verification_status": "verified"},
        },
    ]

    for lp_data in loan_products_data:
        lender = lenders_dict.get(lp_data["lender_name"])
        if not lender:
            continue
        product_data = lp_data["product"].copy()
        product_data["lender_id"] = lenders_dict[lp_data["lender_name"]].id
        product = LoanProduct(**product_data)
        session.add(product)
        await session.flush()

        terms_data = lp_data["terms"].copy()
        terms_data["loan_product_id"] = product.id
        terms = LoanTermVersion(**terms_data)
        session.add(terms)

    # Data sources
    sources_data = [
        {"id": uuid.UUID("11111111-1111-1111-1111-111111111111"), "source_name": "MIT Official Tuition Page", "source_type": "university_official", "source_url": "https://studentfinancialservices.mit.edu/tuition-and-fees", "publisher": "Massachusetts Institute of Technology", "trust_level": "official"},
        {"id": uuid.UUID("22222222-2222-2222-2222-222222222222"), "source_name": "Stanford University Tuition", "source_type": "university_official", "source_url": "https://studentaffairs.stanford.edu/tuition", "publisher": "Stanford University", "trust_level": "official"},
        {"id": uuid.UUID("33333333-3333-3333-3333-333333333333"), "source_name": "UC Berkeley Tuition and Fees", "source_type": "university_official", "source_url": "https://registrar.berkeley.edu/tuition-fees", "publisher": "University of California, Berkeley", "trust_level": "official"},
        {"id": uuid.UUID("44444444-4444-4444-4444-444444444444"), "source_name": "CMU Tuition Rates", "source_type": "university_official", "source_url": "https://www.cmu.edu/hub/tuition.html", "publisher": "Carnegie Mellon University", "trust_level": "official"},
        {"id": uuid.UUID("55555555-5555-5555-5555-555555555555"), "source_name": "Georgia Tech Tuition", "source_type": "university_official", "source_url": "https://www.bursar.gatech.edu/tuition-fees", "publisher": "Georgia Institute of Technology", "trust_level": "official"},
        {"id": uuid.UUID("66666666-6666-6666-6666-666666666666"), "source_name": "UIUC Tuition", "source_type": "university_official", "source_url": "https://registrar.illinois.edu/tuition-fees", "publisher": "University of Illinois Urbana-Champaign", "trust_level": "official"},
        {"id": uuid.UUID("77777777-7777-7777-7777-777777777777"), "source_name": "UT Austin Tuition", "source_type": "university_official", "source_url": "https://tuition.utexas.edu/", "publisher": "University of Texas at Austin", "trust_level": "official"},
        {"id": uuid.UUID("88888888-8888-8888-8888-888888888888"), "source_name": "Purdue Tuition", "source_type": "university_official", "source_url": "https://www.purdue.edu/bursar/tuition/", "publisher": "Purdue University", "trust_level": "official"},
        {"id": uuid.UUID("99999999-9999-9999-9999-999999999999"), "source_name": "UMich Tuition", "source_type": "university_official", "source_url": "https://ro.umich.edu/tuition-residency/tuition-fees", "publisher": "University of Michigan", "trust_level": "official"},
        {"id": uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"), "source_name": "Texas A&M Tuition", "source_type": "university_official", "source_url": "https://studentbusiness.tamu.edu/tuition/", "publisher": "Texas A&M University", "trust_level": "official"},
        {"id": uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"), "source_name": "SBI Education Loan Page", "source_type": "lender_official", "source_url": "https://www.sbi.co.in/web/personal-banking/loans/education-loan", "publisher": "State Bank of India", "trust_level": "official"},
        {"id": uuid.UUID("cccccccc-cccc-cccc-cccc-cccccccccccc"), "source_name": "HDFC Education Loan Page", "source_type": "lender_official", "source_url": "https://www.hdfcbank.com/personal/borrow/education-loan", "publisher": "HDFC Bank", "trust_level": "official"},
        {"id": uuid.UUID("dddddddd-dddd-dddd-dddd-dddddddddddd"), "source_name": "ICICI Education Loan Page", "source_type": "lender_official", "source_url": "https://www.icicibank.com/personal-banking/loans/education-loan", "publisher": "ICICI Bank", "trust_level": "official"},
        {"id": uuid.UUID("eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee"), "source_name": "Axis Bank Education Loan Page", "source_type": "lender_official", "source_url": "https://www.axisbank.com/retail/loans/education-loan", "publisher": "Axis Bank", "trust_level": "official"},
        {"id": uuid.UUID("ffffffff-ffff-ffff-ffff-ffffffffffff"), "source_name": "PNB Education Loan Page", "source_type": "lender_official", "source_url": "https://www.pnbindia.in/education-loan.html", "publisher": "Punjab National Bank", "trust_level": "official"},
        {"id": uuid.UUID("11111111-2222-3333-4444-555555555555"), "source_name": "Numbeo Cost of Living", "source_type": "third_party", "source_url": "https://www.numbeo.com/cost-of-living/", "publisher": "Numbeo", "trust_level": "estimated"},
    ]

    sources = [DataSource(**data) for data in sources_data]
    session.add_all(sources)
    await session.flush()

    # Source records
    source_records_data = [
        {
            "id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "data_source_id": uuid.UUID("11111111-1111-1111-1111-111111111111"),
            "entity_type": "tuition",
            "entity_id": str(uuid.UUID("a1a1a1a1-a1a1-a1a1-a1a1-a1a1a1a1a1a1")),
            "retrieved_at": datetime(2024, 1, 15, 10, 0, 0),
            "published_at": datetime(2024, 1, 10, 10, 0, 0),
            "verified_at": datetime(2024, 1, 20, 10, 0, 0),
            "valid_from": date(2024, 1, 1),
            "valid_until": date(2025, 12, 31),
            "verification_status": "verified",
            "evidence_reference": "Official MIT tuition page",
        },
        {
            "id": uuid.UUID("33333333-3333-3333-3333-333333333333"),
            "data_source_id": uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "entity_type": "tuition",
            "entity_id": str(uuid.UUID("b1b1b1b1-b1b1-b1b1-b1b1-b1b1b1b1b1b1")),
            "retrieved_at": datetime(2024, 1, 15, 10, 0, 0),
            "published_at": datetime(2024, 1, 10, 10, 0, 0),
            "verified_at": datetime(2024, 1, 20, 10, 0, 0),
            "valid_from": date(2024, 1, 1),
            "valid_until": date(2025, 12, 31),
            "verification_status": "verified",
            "evidence_reference": "Official Stanford tuition page",
        },
    ]

    source_records = [SourceRecord(**data) for data in source_records_data]
    session.add_all(source_records)
    await session.flush()

    await session.commit()
