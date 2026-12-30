from decimal import Decimal

import pytest

from app.financial_engine.funding_gap import FundingGapResult, calculate_funding_gap


class TestCalculateFundingGap:
    def test_funding_gap_positive(self):
        result = calculate_funding_gap(
            total_cost=Decimal("1000000"),
            savings=Decimal("200000"),
            family_contribution=Decimal("300000"),
            confirmed_scholarships=Decimal("100000"),
            currency="INR",
        )
        assert isinstance(result, FundingGapResult)
        assert result.total_cost == Decimal("1000000.00")
        assert result.confirmed_funding == Decimal("600000.00")
        assert result.funding_gap == Decimal("400000.00")
        assert result.surplus == Decimal("0.00")

    def test_surplus_when_funding_exceeds_cost(self):
        result = calculate_funding_gap(
            total_cost=Decimal("1000000"),
            savings=Decimal("500000"),
            family_contribution=Decimal("400000"),
            confirmed_scholarships=Decimal("200000"),
            currency="INR",
        )
        assert result.confirmed_funding == Decimal("1100000.00")
        assert result.funding_gap == Decimal("0.00")
        assert result.surplus == Decimal("100000.00")

    def test_zero_funding(self):
        result = calculate_funding_gap(
            total_cost=Decimal("1000000"),
            savings=Decimal("0"),
            family_contribution=Decimal("0"),
            confirmed_scholarships=Decimal("0"),
            currency="INR",
        )
        assert result.confirmed_funding == Decimal("0.00")
        assert result.funding_gap == Decimal("1000000.00")
        assert result.surplus == Decimal("0.00")

    def test_exact_match(self):
        result = calculate_funding_gap(
            total_cost=Decimal("1000000"),
            savings=Decimal("500000"),
            family_contribution=Decimal("300000"),
            confirmed_scholarships=Decimal("200000"),
            currency="INR",
        )
        assert result.confirmed_funding == Decimal("1000000.00")
        assert result.funding_gap == Decimal("0.00")
        assert result.surplus == Decimal("0.00")

    def test_negative_savings_raises(self):
        with pytest.raises(ValueError, match="Savings cannot be negative"):
            calculate_funding_gap(
                total_cost=Decimal("1000000"),
                savings=Decimal("-10000"),
                family_contribution=Decimal("0"),
                confirmed_scholarships=Decimal("0"),
                currency="INR",
            )

    def test_negative_scholarship_raises(self):
        with pytest.raises(ValueError, match="Confirmed scholarships cannot be negative"):
            calculate_funding_gap(
                total_cost=Decimal("1000000"),
                savings=Decimal("0"),
                family_contribution=Decimal("0"),
                confirmed_scholarships=Decimal("-10000"),
                currency="INR",
            )
