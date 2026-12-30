from decimal import Decimal

import pytest

from app.financial_engine.emi import EMIResult, calculate_emi


class TestCalculateEMI:
    def test_standard_emi(self):
        result = calculate_emi(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=120,
            currency="INR",
        )
        assert isinstance(result, EMIResult)
        assert result.emi == Decimal("13215.07")
        assert result.total_interest == Decimal("585808.40")
        assert result.total_repayment == Decimal("1585808.40")

    def test_zero_interest(self):
        result = calculate_emi(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0"),
            tenure_months=120,
            currency="INR",
        )
        assert result.emi == Decimal("8333.33")
        assert result.total_interest == Decimal("0")
        assert result.total_repayment == Decimal("1000000.00")

    def test_short_tenure(self):
        result = calculate_emi(
            principal=Decimal("500000"),
            annual_interest_rate=Decimal("0.12"),
            tenure_months=12,
            currency="INR",
        )
        assert result.emi == Decimal("44424.44")

    def test_long_tenure(self):
        result = calculate_emi(
            principal=Decimal("2000000"),
            annual_interest_rate=Decimal("0.09"),
            tenure_months=180,
            currency="INR",
        )
        assert result.emi == Decimal("20285.33")

    def test_invalid_tenure_raises(self):
        with pytest.raises(ValueError, match="Tenure must be positive"):
            calculate_emi(
                principal=Decimal("1000000"),
                annual_interest_rate=Decimal("0.10"),
                tenure_months=0,
            )

    def test_negative_principal_raises(self):
        with pytest.raises(ValueError, match="Principal cannot be negative"):
            calculate_emi(
                principal=Decimal("-1000000"),
                annual_interest_rate=Decimal("0.10"),
                tenure_months=120,
            )

    def test_known_values(self):
        # Standard test case: 10L at 10% for 10 years
        result = calculate_emi(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=120,
            currency="INR",
        )
        # EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        # P = 1000000, r = 0.10/12 = 0.008333..., n = 120
        # EMI ≈ 13215.07
        assert result.emi == Decimal("13215.07")
