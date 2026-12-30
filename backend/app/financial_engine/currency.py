from dataclasses import dataclass
from decimal import Decimal

from app.financial_engine.money import quantize_money, to_decimal


@dataclass(frozen=True)
class ExchangeRate:
    base_currency: str
    quote_currency: str
    rate: Decimal
    provider: str
    observed_at: str

    def __post_init__(self) -> None:
        if self.rate <= 0:
            raise ValueError("Exchange rate must be positive")
        if not self.base_currency or not self.quote_currency:
            raise ValueError("Currency codes cannot be empty")


@dataclass(frozen=True)
class ConvertedAmount:
    original_amount: Decimal
    original_currency: str
    converted_amount: Decimal
    display_currency: str
    exchange_rate: ExchangeRate


def convert_currency(
    amount: Decimal,
    exchange_rate: ExchangeRate,
    target_currency: str | None = None,
    *,
    source_currency: str | None = None,
) -> ConvertedAmount:
    if target_currency is None:
        target_currency = exchange_rate.quote_currency

    source = source_currency or exchange_rate.base_currency
    if source == target_currency:
        converted = amount
    elif source == exchange_rate.quote_currency and target_currency == exchange_rate.base_currency:
        converted = amount / exchange_rate.rate
    elif source != exchange_rate.base_currency:
        raise ValueError("Cannot convert source currency")
    elif exchange_rate.base_currency == target_currency:
        converted = amount
    elif exchange_rate.quote_currency == target_currency:
        converted = amount * exchange_rate.rate
    else:
        raise ValueError(
            f"Cannot convert from {exchange_rate.base_currency} to {target_currency} "
            f"using rate {exchange_rate.base_currency}/{exchange_rate.quote_currency}"
        )

    return ConvertedAmount(
        original_amount=amount,
        original_currency=source,
        converted_amount=quantize_money(converted, target_currency),
        display_currency=target_currency,
        exchange_rate=exchange_rate,
    )


def convert_with_rate(
    amount: Decimal,
    from_currency: str,
    to_currency: str,
    rate: Decimal,
    provider: str = "manual",
    observed_at: str = "",
) -> ConvertedAmount:
    fx = ExchangeRate(
        base_currency=from_currency,
        quote_currency=to_currency,
        rate=to_decimal(rate),
        provider=provider,
        observed_at=observed_at,
    )
    return convert_currency(amount, fx, to_currency)


class CurrencyConverter:
    def __init__(self, exchange_rate: ExchangeRate):
        self.exchange_rate = exchange_rate

    def convert(self, amount: Decimal, target_currency: str | None = None) -> ConvertedAmount:
        return convert_currency(amount, self.exchange_rate, target_currency)

    def convert_to_display(self, amount: Decimal) -> ConvertedAmount:
        return self.convert(amount, self.exchange_rate.quote_currency)
