import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_maker
from app.models.course import Course
from app.models.university import University


async def seed_courses(session: AsyncSession) -> None:
    # Get universities
    uni_result = await session.execute(select(University))
    universities = {u.slug: u for u in uni_result.scalars().all()}

    courses_data = [
        # MIT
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
        # Stanford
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
        # UC Berkeley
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
        # CMU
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
        # Georgia Tech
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
        # UIUC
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
        # UT Austin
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
        # Purdue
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
        # UMich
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
        # Texas A&M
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
        existing = await session.execute(
            select(Course).where(
                Course.university_id == course_data["university_id"],
                Course.slug == course_data["slug"],
            )
        )
        if existing.scalar_one_or_none():
            print(f"Course {course_data['name']} at university {course_data['university_id']} already exists, skipping")
            continue

        course = Course(**course_data)
        session.add(course)
        print(f"Added course: {course_data['name']}")

    await session.commit()
    print("Courses seeded successfully")


async def main():
    async with async_session_maker() as session:
        await seed_courses(session)


if __name__ == "__main__":
    asyncio.run(main())
