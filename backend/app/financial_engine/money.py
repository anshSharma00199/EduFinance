from decimal import ROUND_HALF_UP, Decimal, getcontext

Number = int | float | str | Decimal

getcontext().prec = 28
getcontext().rounding = ROUND_HALF_UP


def to_decimal(value: Number) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        raise ValueError("Float values are not allowed for financial calculations. Use string or Decimal.")
    return Decimal(str(value))


def validate_positive(value: Number, field_name: str = "value") -> Decimal:
    dec = to_decimal(value)
    if not dec:
        raise ValueError(f'{field_name} cannot be negative or zero')
    if dec < 0:
        raise ValueError(f"{field_name} cannot be negative")
    return dec


def validate_non_negative(value: Number, field_name: str = "value") -> Decimal:
    dec = to_decimal(value)
    if dec < 0:
        raise ValueError(f"{field_name} cannot be negative")
    return dec


def validate_rate(value: Number, field_name: str = "rate") -> Decimal:
    dec = to_decimal(value)
    if dec < 0:
        raise ValueError(f"{field_name} cannot be negative")
    return dec


def safe_add(a: Number, b: Number) -> Decimal:
    return to_decimal(a) + to_decimal(b)


def safe_subtract(a: Number, b: Number) -> Decimal:
    return to_decimal(a) - to_decimal(b)


def safe_multiply(a: Number, b: Number) -> Decimal:
    return to_decimal(a) * to_decimal(b)


def safe_divide(a: Number, b: Number) -> Decimal:
    divisor = to_decimal(b)
    if divisor == 0:
        raise ValueError("Division by zero")
    return to_decimal(a) / divisor


def to_percentage(value: Number) -> Decimal:
    return to_decimal(value) / Decimal("100")


def from_percentage(value: Number) -> Decimal:
    return to_decimal(value) * Decimal("100")


def quantize_money(value: Number, currency: str = "USD") -> Decimal:
    dec = to_decimal(value)
    precision_map = {
        "USD": Decimal("0.01"),
        "INR": Decimal("0.01"),
        "EUR": Decimal("0.01"),
        "GBP": Decimal("0.01"),
        "JPY": Decimal("1"),
        "KWD": Decimal("0.001"),
        "BHD": Decimal("0.001"),
        "OMR": Decimal("0.001"),
        "JOD": Decimal("0.001"),
    }
    quant = precision_map.get(currency.upper(), Decimal("0.01"))
    return dec.quantize(quant, rounding=ROUND_HALF_UP)


def quantize_rate(value: Number) -> Decimal:
    dec = to_decimal(value)
    return dec.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)


def quantize_percentage(value: Number) -> Decimal:
    dec = to_decimal(value)
    return dec.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)


def round_emi(value: Number, currency: str = "USD") -> Decimal:
    dec = to_decimal(value)
    return dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def round_interest(value: Number) -> Decimal:
    return quantize_money(value)


def round_principal(value: Number) -> Decimal:
    return quantize_money(value)
