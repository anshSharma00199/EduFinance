from decimal import Decimal

import pytest

from app.financial_engine.cost_models import BillingPeriod
from app.financial_engine.tuition import (
    TuitionBreakdown,
    calculate_tuition_projection,
)


class TestCalculateTuitionProjection:
    def test_annual_billing(self):
        result = calculate_tuition_projection(
            base_tuition=Decimal("50000"),
            duration_months=24,
            annual_growth_rate=Decimal("0.05"),
            billing_period=BillingPeriod.ANNUAL,
            currency="USD",
        )
        assert isinstance(result, TuitionBreakdown)
        assert len(result.projections) == 2
        assert result.projections[0].total_year_amount == Decimal("50000.00")
        assert result.projections[1].total_year_amount == Decimal("52500.00")
        assert result.total_tuition == Decimal("102500.00")

    def test_semester_billing(self):
        result = calculate_tuition_projection(
            base_tuition=Decimal("50000"),
            duration_months=24,
            annual_growth_rate=Decimal("0.05"),
            billing_period=BillingPeriod.SEMESTER,
            currency="USD",
        )
        assert len(result.projections) == 2
        assert result.projections[0].payments == [Decimal("25000.00"), Decimal("25000.00")]
        assert result.projections[1].payments == [Decimal("26250.00"), Decimal("26250.00")]

    def test_zero_growth(self):
        result = calculate_tuition_projection(
            base_tuition=Decimal("50000"),
            duration_months=24,
            annual_growth_rate=Decimal("0"),
            billing_period=BillingPeriod.ANNUAL,
            currency="USD",
        )
        assert result.projections[0].total_year_amount == Decimal("50000.00")
        assert result.projections[1].total_year_amount == Decimal("50000.00")
        assert result.total_tuition == Decimal("100000.00")

    def test_single_year(self):
        result = calculate_tuition_projection(
            base_tuition=Decimal("50000"),
            duration_months=12,
            annual_growth_rate=Decimal("0.05"),
            billing_period=BillingPeriod.ANNUAL,
            currency="USD",
        )
        assert len(result.projections) == 1
        assert result.total_tuition == Decimal("50000.00")

    def test_invalid_duration_raises(self):
        with pytest.raises(ValueError, match="Duration must be positive"):
            calculate_tuition_projection(
                base_tuition=Decimal("50000"),
                duration_months=0,
                annual_growth_rate=Decimal("0.05"),
            )

    def test_negative_tuition_raises(self):
        with pytest.raises(ValueError, match="Base tuition cannot be negative"):
            calculate_tuition_projection(
                base_tuition=Decimal("-1000"),
                duration_months=24,
                annual_growth_rate=Decimal("0.05"),
            )

    def test_negative_growth_raises(self):
        with pytest.raises(ValueError, match="Growth rate cannot be negative"):
            calculate_tuition_projection(
                base_tuition=Decimal("50000"),
                duration_months=24,
                annual_growth_rate=Decimal("-0.05"),
            )
