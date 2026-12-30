import uuid
from datetime import date
from decimal import Decimal

from app.models.country import Country
from app.models.course import Course
from app.models.lender import Lender
from app.models.living_cost import LivingCostRecord
from app.models.loan_product import LoanProduct
from app.models.loan_term import LoanTermVersion
from app.models.tuition import TuitionRecord
from app.models.university import University


class TestCountryModel:
    async def test_create_country(self, test_session):
        country = Country(
            id=uuid.uuid4(),
            name="Test Country",
            iso_code="TST",
            currency_code="TST",
        )
        test_session.add(country)
        await test_session.commit()
        assert country.id is not None


class TestUniversityModel:
    async def test_create_university(self, test_session):
        country = Country(
            id=uuid.uuid4(),
            name="Test Country",
            iso_code="TST",
            currency_code="TST",
        )
        test_session.add(country)
        await test_session.commit()

        uni = University(
            id=uuid.uuid4(),
            country_id=country.id,
            name="Test University",
            slug="test-university",
            city="Test City",
            website_url="https://test.edu",
        )
        test_session.add(uni)
        await test_session.commit()
        assert uni.id is not None
        assert uni.slug == "test-university"


class TestCourseModel:
    async def test_create_course(self, test_session):
        country = Country(
            id=uuid.uuid4(),
            name="Test Country",
            iso_code="TST",
            currency_code="TST",
        )
        test_session.add(country)
        await test_session.commit()

        uni = University(
            id=uuid.uuid4(),
            country_id=country.id,
            name="Test University",
            slug="test-university",
            city="Test City",
            website_url="https://test.edu",
        )
        test_session.add(uni)
        await test_session.commit()

        course = Course(
            id=uuid.uuid4(),
            university_id=uni.id,
            name="Test Course",
            slug="test-course",
            degree_type="Master of Science",
            field_of_study="Computer Science",
            duration_months=24,
        )
        test_session.add(course)
        await test_session.commit()
        assert course.id is not None
        assert course.duration_months == 24


class TestTuitionRecord:
    async def test_create_tuition(self, test_session):
        country = Country(
            id=uuid.uuid4(),
            name="Test Country",
            iso_code="TST",
            currency_code="TST",
        )
        test_session.add(country)
        await test_session.commit()

        uni = University(
            id=uuid.uuid4(),
            country_id=country.id,
            name="Test University",
            slug="test-university",
            city="Test City",
            website_url="https://test.edu",
        )
        test_session.add(uni)
        await test_session.commit()

        course = Course(
            id=uuid.uuid4(),
            university_id=uni.id,
            name="Test Course",
            slug="test-course",
            degree_type="Master of Science",
            field_of_study="Computer Science",
            duration_months=24,
        )
        test_session.add(course)
        await test_session.commit()

        tuition = TuitionRecord(
            id=uuid.uuid4(),
            course_id=course.id,
            academic_year="2024-25",
            fee_category="tuition",
            amount=Decimal("50000.0000"),
            currency="USD",
            billing_period="annual",
            effective_from=date(2024, 1, 1),
            effective_until=date(2025, 12, 31),
        )
        test_session.add(tuition)
        await test_session.commit()
        assert tuition.amount == Decimal("50000.0000")


class TestLivingCostRecord:
    async def test_create_living_cost(self, test_session):
        country = Country(
            id=uuid.uuid4(),
            name="Test Country",
            iso_code="TST",
            currency_code="TST",
        )
        test_session.add(country)
        await test_session.commit()

        living = LivingCostRecord(
            id=uuid.uuid4(),
            country_id=country.id,
            city="Test City",
            expense_category="accommodation",
            accommodation_type="shared",
            amount=Decimal("1000.0000"),
            currency="USD",
            billing_period="monthly",
            effective_from=date(2024, 1, 1),
            effective_until=date(2025, 12, 31),
        )
        test_session.add(living)
        await test_session.commit()
        assert living.amount == Decimal("1000.0000")


class TestLenderModel:
    async def test_create_lender(self, test_session):
        lender = Lender(
            id=uuid.uuid4(),
            name="Test Bank",
            country="India",
            website_url="https://testbank.com",
        )
        test_session.add(lender)
        await test_session.commit()
        assert lender.name == "Test Bank"


class TestLoanProductModel:
    async def test_create_loan_product(self, test_session):
        lender = Lender(
            id=uuid.uuid4(),
            name="Test Bank",
            country="India",
            website_url="https://testbank.com",
        )
        test_session.add(lender)
        await test_session.commit()

        product = LoanProduct(
            id=uuid.uuid4(),
            lender_id=lender.id,
            product_name="Test Education Loan",
            currency="INR",
            min_loan_amount=Decimal("100000.0000"),
            max_loan_amount=Decimal("10000000.0000"),
        )
        test_session.add(product)
        await test_session.commit()
        assert product.min_loan_amount == Decimal("100000.0000")


class TestLoanTermVersion:
    async def test_create_loan_term(self, test_session):
        lender = Lender(
            id=uuid.uuid4(),
            name="Test Bank",
            country="India",
            website_url="https://testbank.com",
        )
        test_session.add(lender)
        await test_session.commit()

        product = LoanProduct(
            id=uuid.uuid4(),
            lender_id=lender.id,
            product_name="Test Education Loan",
            currency="INR",
            min_loan_amount=Decimal("100000.0000"),
            max_loan_amount=Decimal("10000000.0000"),
        )
        test_session.add(product)
        await test_session.commit()

        term = LoanTermVersion(
            id=uuid.uuid4(),
            loan_product_id=product.id,
            interest_rate_min=Decimal("9.50"),
            interest_rate_max=Decimal("11.50"),
            interest_type="floating",
            fixed_or_floating="floating",
            processing_fee=Decimal("10000.0000"),
            collateral_requirement="Required above 7.5L",
            moratorium_months=12,
            repayment_tenure_months=180,
            interest_accrual_method="simple",
            capitalization_method="at_moratorium_end",
            effective_from=date(2024, 1, 1),
        )
        test_session.add(term)
        await test_session.commit()
        assert term.interest_rate_min == Decimal("9.50")
