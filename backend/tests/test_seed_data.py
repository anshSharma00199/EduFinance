import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.country import Country
from app.models.course import Course
from app.models.data_source import DataSource
from app.models.lender import Lender
from app.models.living_cost import LivingCostRecord
from app.models.loan_product import LoanProduct
from app.models.loan_term import LoanTermVersion
from app.models.source_record import SourceRecord
from app.models.university import University


class TestSeedData:
    @pytest.mark.asyncio
    async def test_countries_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(Country.id)))
        count = result.scalar()
        assert count >= 2

    @pytest.mark.asyncio
    async def test_usa_exists(self, test_session: AsyncSession):
        result = await test_session.execute(
            select(Country).where(Country.iso_code == "USA")
        )
        usa = result.scalar_one_or_none()
        assert usa is not None
        assert usa.currency_code == "USD"

    @pytest.mark.asyncio
    async def test_india_exists(self, test_session: AsyncSession):
        result = await test_session.execute(
            select(Country).where(Country.iso_code == "IND")
        )
        india = result.scalar_one_or_none()
        assert india is not None
        assert india.currency_code == "INR"

    @pytest.mark.asyncio
    async def test_universities_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(University.id)))
        count = result.scalar()
        assert count >= 10

    @pytest.mark.asyncio
    async def test_courses_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(Course.id)))
        count = result.scalar()
        assert count >= 15

    @pytest.mark.asyncio
    async def test_living_costs_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(LivingCostRecord.id)))
        count = result.scalar()
        assert count >= 80

    @pytest.mark.asyncio
    async def test_lenders_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(Lender.id)))
        count = result.scalar()
        assert count >= 5

    @pytest.mark.asyncio
    async def test_loan_products_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(LoanProduct.id)))
        count = result.scalar()
        assert count >= 5

    @pytest.mark.asyncio
    async def test_loan_terms_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(LoanTermVersion.id)))
        count = result.scalar()
        assert count >= 5

    @pytest.mark.asyncio
    async def test_data_sources_seeded(self, test_session: AsyncSession):
        result = await test_session.execute(select(func.count(DataSource.id)))
        count = result.scalar()
        assert count >= 15

    @pytest.mark.asyncio
    async def test_source_records_linked(self, test_session: AsyncSession):
        result = await test_session.execute(
            select(SourceRecord).where(SourceRecord.verification_status == "verified")
        )
        verified = result.scalars().all()
        assert len(verified) > 0
