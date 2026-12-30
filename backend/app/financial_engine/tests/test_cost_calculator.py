from decimal import Decimal

import pytest

from app.financial_engine.cost_calculator import (
    EducationCostResult,
    calculate_education_cost,
)
from app.financial_engine.currency import ExchangeRate


class TestCalculateEducationCost:
    @pytest.fixture
    def exchange_rate(self):
        return ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.00"),
            provider="test",
            observed_at="2024-01-01",
        )

    def test_basic_calculation(self, exchange_rate):
        result = calculate_education_cost(
            base_tuition=Decimal("50000"),
            duration_months=24,
            annual_tuition_growth=Decimal("0.05"),
            annual_living_cost_growth=Decimal("0.04"),
            monthly_living_cost=Decimal("1500"),
            accommodation_type="shared",
            display_currency="INR",
            exchange_rate=exchange_rate,
        )
        assert isinstance(result, EducationCostResult)
        assert result.currency == "INR"
        assert result.destination_currency == "USD"
        assert result.total_cost > 0
        assert len(result.expense_records) > 0
        assert result.exchange_rate.rate == Decimal("83.00")

    def test_with_emergency_reserve(self, exchange_rate):
        result = calculate_education_cost(
            base_tuition=Decimal("50000"),
            duration_months=24,
            annual_tuition_growth=Decimal("0.05"),
            annual_living_cost_growth=Decimal("0.04"),
            monthly_living_cost=Decimal("1500"),
            accommodation_type="shared",
            display_currency="INR",
            exchange_rate=exchange_rate,
            include_emergency_reserve=True,
            emergency_reserve_percent=Decimal("0.05"),
        )
        reserve_records = [r for r in result.expense_records if r.category == "emergency_reserve"]
        assert len(reserve_records) == 1
        assert reserve_records[0].converted_amount > 0

    def test_without_emergency_reserve(self, exchange_rate):
        result = calculate_education_cost(
            base_tuition=Decimal("50000"),
            duration_months=24,
            annual_tuition_growth=Decimal("0.05"),
            annual_living_cost_growth=Decimal("0.04"),
            monthly_living_cost=Decimal("1500"),
            accommodation_type="shared",
            display_currency="INR",
            exchange_rate=exchange_rate,
            include_emergency_reserve=False,
        )
        reserve_records = [r for r in result.expense_records if r.category == "emergency_reserve"]
        assert len(reserve_records) == 0

    def test_with_insurance(self, exchange_rate):
        result = calculate_education_cost(
            base_tuition=Decimal("50000"),
            duration_months=24,
            annual_tuition_growth=Decimal("0.05"),
            annual_living_cost_growth=Decimal("0.04"),
            monthly_living_cost=Decimal("1500"),
            accommodation_type="shared",
            display_currency="INR",
            exchange_rate=exchange_rate,
            insurance_annual=Decimal("1000"),
        )
        insurance_records = [r for r in result.expense_records if r.category == "insurance"]
        assert len(insurance_records) == 2

    def test_invalid_duration_raises(self, exchange_rate):
        with pytest.raises(ValueError, match="Duration must be positive"):
            calculate_education_cost(
                base_tuition=Decimal("50000"),
                duration_months=0,
                annual_tuition_growth=Decimal("0.05"),
                annual_living_cost_growth=Decimal("0.04"),
                monthly_living_cost=Decimal("1500"),
                accommodation_type="shared",
                display_currency="INR",
                exchange_rate=exchange_rate,
            )

    def test_negative_tuition_raises(self, exchange_rate):
        with pytest.raises(ValueError, match="Base tuition cannot be negative"):
            calculate_education_cost(
                base_tuition=Decimal("-1000"),
                duration_months=24,
                annual_tuition_growth=Decimal("0.05"),
                annual_living_cost_growth=Decimal("0.04"),
                monthly_living_cost=Decimal("1500"),
                accommodation_type="shared",
                display_currency="INR",
                exchange_rate=exchange_rate,
            )
