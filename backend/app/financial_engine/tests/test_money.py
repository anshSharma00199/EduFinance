from decimal import Decimal

import pytest

from app.financial_engine.money import (
    from_percentage,
    quantize_money,
    quantize_rate,
    round_emi,
    safe_add,
    safe_divide,
    safe_multiply,
    safe_subtract,
    to_decimal,
    to_percentage,
    validate_non_negative,
    validate_positive,
)


class TestToDecimal:
    def test_from_int(self):
        assert to_decimal(10) == Decimal("10")

    def test_from_string(self):
        assert to_decimal("10.50") == Decimal("10.50")

    def test_from_decimal(self):
        d = Decimal("10.50")
        assert to_decimal(d) == d

    def test_from_float_raises(self):
        with pytest.raises(ValueError, match="Float values are not allowed"):
            to_decimal(10.5)

    def test_negative_string(self):
        assert to_decimal("-10.50") == Decimal("-10.50")


class TestValidatePositive:
    def test_positive_int(self):
        assert validate_positive(10, "test") == Decimal("10")

    def test_positive_string(self):
        assert validate_positive("10.50", "test") == Decimal("10.50")

    def test_zero_raises(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            validate_positive(0, "test")

    def test_negative_raises(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            validate_positive(-10, "test")


class TestValidateNonNegative:
    def test_positive(self):
        assert validate_non_negative(10, "test") == Decimal("10")

    def test_zero(self):
        assert validate_non_negative(0, "test") == Decimal("0")

    def test_negative_raises(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            validate_non_negative(-10, "test")


class TestSafeOperations:
    def test_safe_add(self):
        assert safe_add("10.50", "5.25") == Decimal("15.75")

    def test_safe_subtract(self):
        assert safe_subtract("10.50", "5.25") == Decimal("5.25")

    def test_safe_multiply(self):
        assert safe_multiply("10.50", "2") == Decimal("21.00")

    def test_safe_divide(self):
        assert safe_divide("10.50", "2") == Decimal("5.25")

    def test_safe_divide_by_zero_raises(self):
        with pytest.raises(ValueError, match="Division by zero"):
            safe_divide("10", "0")


class TestPercentage:
    def test_to_percentage(self):
        assert to_percentage("50") == Decimal("0.50")
        assert to_percentage("100") == Decimal("1.00")

    def test_from_percentage(self):
        assert from_percentage("0.50") == Decimal("50.00")
        assert from_percentage("1") == Decimal("100.00")


class TestQuantize:
    def test_quantize_money_usd(self):
        assert quantize_money("10.555", "USD") == Decimal("10.56")
        assert quantize_money("10.554", "USD") == Decimal("10.55")

    def test_quantize_money_inr(self):
        assert quantize_money("10.555", "INR") == Decimal("10.56")

    def test_quantize_money_jpy(self):
        assert quantize_money("1055.5", "JPY") == Decimal("1056")

    def test_quantize_rate(self):
        assert quantize_rate("0.05555555") == Decimal("0.055556")

    def test_round_emi(self):
        assert round_emi("10555.555", "INR") == Decimal("10555.56")
