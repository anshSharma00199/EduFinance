import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import (
    Country,
    Course,
    DataSource,
    Lender,
    LivingCostRecord,
    LoanProduct,
    LoanTermVersion,
    University,
)


def seed_countries(session):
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
        existing = session.query(Country).filter(Country.iso_code == country_data["iso_code"]).first()
        if existing:
            print(f"Country {country_data['name']} already exists, skipping")
            continue

        country = Country(**country_data)
        session.add(country)
        print(f"Added country: {country_data['name']}")

    session.commit()
    print("Countries seeded successfully")


def seed_universities(session):
    usa = session.query(Country).filter(Country.iso_code == "USA").first()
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
        existing = session.query(University).filter(University.slug == uni_data["slug"]).first()
        if existing:
            print(f"University {uni_data['name']} already exists, skipping")
            continue

        university = University(**uni_data)
        session.add(university)
        print(f"Added university: {uni_data['name']}")

    session.commit()
    print("Universities seeded successfully")


def seed_courses(session):
    universities = {u.slug: u for u in session.query(University).all()}

    courses_data = [
        {
            "id": uuid.UUID("a1a1a1a1-a1a1-a1a1-a1a1-a1a1a1a1a1a1"),
            "university_id": universities["mit"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("a2a2a2a2-a2a2-a2a2-a2a2-a2a2a2a2a2a2"),
            "university_id": universities["mit"].id,
            "name": "Master of Engineering in Electrical Engineering",
            "slug": "meng-electrical-engineering",
            "degree_type": "Master of Engineering (MEng)",
            "field_of_study": "Electrical Engineering",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("b1b1b1b1-b1b1-b1b1-b1b1-b1b1b1b1b1b1"),
            "university_id": universities["stanford"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("b2b2b2b2-b2b2-b2b2-b2b2-b2b2b2b2b2b2"),
            "university_id": universities["stanford"].id,
            "name": "Master of Business Administration",
            "slug": "mba",
            "degree_type": "Master of Business Administration (MBA)",
            "field_of_study": "Business Administration",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("c1c1c1c1-c1c1-c1c1-c1c1-c1c1c1c1c1c1"),
            "university_id": universities["uc-berkeley"].id,
            "name": "Master of Science in Data Science",
            "slug": "ms-data-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Data Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("c2c2c2c2-c2c2-c2c2-c2c2-c2c2c2c2c2c2"),
            "university_id": universities["uc-berkeley"].id,
            "name": "Master of Engineering in Mechanical Engineering",
            "slug": "meng-mechanical-engineering",
            "degree_type": "Master of Engineering (MEng)",
            "field_of_study": "Mechanical Engineering",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("d1d1d1d1-d1d1-d1d1-d1d1-d1d1d1d1d1d1"),
            "university_id": universities["cmu"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("d2d2d2d2-d2d2-d2d2-d2d2-d2d2d2d2d2d2"),
            "university_id": universities["cmu"].id,
            "name": "Master of Science in Artificial Intelligence",
            "slug": "ms-artificial-intelligence",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Artificial Intelligence",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("e1e1e1e1-e1e1-e1e1-e1e1-e1e1e1e1e1e1"),
            "university_id": universities["georgia-tech"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("e2e2e2e2-e2e2-e2e2-e2e2-e2e2e2e2e2e2"),
            "university_id": universities["georgia-tech"].id,
            "name": "Master of Science in Electrical Engineering",
            "slug": "ms-electrical-engineering",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Electrical Engineering",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("f1f1f1f1-f1f1-f1f1-f1f1-f1f1f1f1f1f1"),
            "university_id": universities["uiuc"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("f2f2f2f2-f2f2-f2f2-f2f2-f2f2f2f2f2f2"),
            "university_id": universities["uiuc"].id,
            "name": "Master of Engineering in Civil Engineering",
            "slug": "meng-civil-engineering",
            "degree_type": "Master of Engineering (MEng)",
            "field_of_study": "Civil Engineering",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("1a1a1a1a-1a1a-1a1a-1a1a-1a1a1a1a1a1a"),
            "university_id": universities["ut-austin"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("2b2b2b2b-2b2b-2b2b-2b2b-2b2b2b2b2b2b"),
            "university_id": universities["purdue"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("3c3c3c3c-3c3c-3c3c-3c3c-3c3c3c3c3c3c"),
            "university_id": universities["umich"].id,
            "name": "Master of Science in Computer Science",
            "slug": "ms-computer-science",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Science",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
        {
            "id": uuid.UUID("4d4d4d4d-4d4d-4d4d-4d4d-4d4d4d4d4d4d"),
            "university_id": universities["tamu"].id,
            "name": "Master of Science in Computer Engineering",
            "slug": "ms-computer-engineering",
            "degree_type": "Master of Science (MS)",
            "field_of_study": "Computer Engineering",
            "duration_months": 24,
            "study_mode": "full_time",
            "currency_code": "USD",
            "status": "active",
        },
    ]

    for course_data in courses_data:
        existing = session.query(Course).filter(
            Course.university_id == course_data["university_id"],
            Course.slug == course_data["slug"],
        ).first()
        if existing:
            print(f"Course {course_data['name']} already exists, skipping")
            continue

        course = Course(**course_data)
        session.add(course)
        print(f"Added course: {course_data['name']}")

    session.commit()
    print("Courses seeded successfully")


def seed_living_costs(session):
    usa = session.query(Country).filter(Country.iso_code == "USA").first()
    if not usa:
        print("USA country not found, skipping living costs")
        return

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

    session.commit()
    print("Living costs seeded successfully")


def seed_lenders(session):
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
        existing = session.query(Lender).filter(Lender.name == lender_data["name"]).first()
        if existing:
            print(f"Lender {lender_data['name']} already exists, skipping")
            continue

        lender = Lender(**lender_data)
        session.add(lender)
        print(f"Added lender: {lender_data['name']}")

    session.commit()
    print("Lenders seeded successfully")


def seed_loan_products(session):
    lenders = {l.name: l for l in session.query(Lender).all()}

    loan_products_data = [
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
                "verification_status": "verified",
            },
        },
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
                "verification_status": "verified",
            },
        },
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
                "verification_status": "verified",
            },
        },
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
                "verification_status": "verified",
            },
        },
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
                "verification_status": "verified",
            },
        },
    ]

    for lp_data in loan_products_data:
        lender = lenders.get(lp_data["lender_name"])
        if not lender:
            print(f"Lender {lp_data['lender_name']} not found, skipping")
            continue

        existing = session.query(LoanProduct).filter(LoanProduct.id == lp_data["product"]["id"]).first()
        if existing:
            print(f"Loan product {lp_data['product']['product_name']} already exists, skipping")
            continue

        product_data = lp_data["product"].copy()
        product_data["lender_id"] = lender.id
        product = LoanProduct(**product_data)
        session.add(product)
        print(f"Added loan product: {product_data['product_name']}")

        terms_data = lp_data["terms"].copy()
        terms_data["loan_product_id"] = product.id
        terms = LoanTermVersion(**terms_data)
        session.add(terms)
        print(f"  Added terms for {product_data['product_name']}")

    session.commit()
    print("Loan products seeded successfully")


def seed_sources(session):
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
        existing = session.query(DataSource).filter(DataSource.source_url == source_data["source_url"]).first()
        if existing:
            print(f"Source {source_data['source_name']} already exists, skipping")
            continue

        source = DataSource(**source_data)
        session.add(source)
        print(f"Added source: {source_data['source_name']}")

    session.commit()
    print("Sources seeded successfully")


def main():
    print("Starting database seeding...")
    print("=" * 50)

    # Create engine and session
    engine = create_engine("sqlite:///edufinance_dev.db", echo=False, connect_args={"check_same_thread": False})
    session_factory = sessionmaker(bind=engine)
    session = session_factory()

    try:
        print("\n1. Seeding countries...")
        seed_countries(session)

        print("\n2. Seeding universities...")
        seed_universities(session)

        print("\n3. Seeding courses...")
        seed_courses(session)

        print("\n4. Seeding living costs...")
        seed_living_costs(session)

        print("\n5. Seeding lenders...")
        seed_lenders(session)

        print("\n6. Seeding loan products...")
        seed_loan_products(session)

        print("\n7. Seeding data sources...")
        seed_sources(session)

        print("\n" + "=" * 50)
        print("All seeding completed successfully!")
    except Exception as e:
        session.rollback()
        print(f"Error during seeding: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
