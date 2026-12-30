from decimal import Decimal

import pytest

from app.financial_engine.currency import (
    CurrencyConverter,
    ExchangeRate,
    convert_currency,
    convert_with_rate,
)


class TestExchangeRate:
    def test_valid_rate(self):
        fx = ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.50"),
            provider="test",
            observed_at="2024-01-01",
        )
        assert fx.base_currency == "USD"
        assert fx.quote_currency == "INR"
        assert fx.rate == Decimal("83.50")

    def test_invalid_rate_raises(self):
        with pytest.raises(ValueError, match="must be positive"):
            ExchangeRate(
                base_currency="USD",
                quote_currency="INR",
                rate=Decimal("0"),
                provider="test",
                observed_at="2024-01-01",
            )

    def test_empty_currency_raises(self):
        with pytest.raises(ValueError, match="Currency codes cannot be empty"):
            ExchangeRate(
                base_currency="",
                quote_currency="INR",
                rate=Decimal("83.50"),
                provider="test",
                observed_at="2024-01-01",
            )


class TestConvertCurrency:
    def test_usd_to_inr(self):
        fx = ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.50"),
            provider="test",
            observed_at="2024-01-01",
        )
        result = convert_currency(Decimal("1000"), fx, "INR")
        assert result.original_amount == Decimal("1000")
        assert result.original_currency == "USD"
        assert result.converted_amount == Decimal("83500.00")
        assert result.display_currency == "INR"

    def test_inr_to_usd(self):
        fx = ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.50"),
            provider="test",
            observed_at="2024-01-01",
        )
        result = convert_currency(Decimal("83500"), fx, "USD", source_currency="INR")
        assert result.converted_amount == Decimal("1000.00")

    def test_same_currency(self):
        fx = ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.50"),
            provider="test",
            observed_at="2024-01-01",
        )
        result = convert_currency(Decimal("1000"), fx, "USD")
        assert result.converted_amount == Decimal("1000.00")

    def test_invalid_target_currency(self):
        fx = ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.50"),
            provider="test",
            observed_at="2024-01-01",
        )
        with pytest.raises(ValueError, match="Cannot convert"):
            convert_currency(Decimal("1000"), fx, "EUR")


class TestConvertWithRate:
    def test_manual_conversion(self):
        result = convert_with_rate(
            Decimal("1000"),
            "USD",
            "INR",
            Decimal("83.50"),
            provider="manual",
            observed_at="2024-01-01",
        )
        assert result.converted_amount == Decimal("83500.00")
        assert result.exchange_rate.provider == "manual"


class TestCurrencyConverter:
    def test_converter(self):
        fx = ExchangeRate(
            base_currency="USD",
            quote_currency="INR",
            rate=Decimal("83.50"),
            provider="test",
            observed_at="2024-01-01",
        )
        converter = CurrencyConverter(fx)
        result = converter.convert(Decimal("1000"))
        assert result.converted_amount == Decimal("83500.00")
