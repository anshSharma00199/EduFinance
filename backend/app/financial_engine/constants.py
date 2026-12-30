from decimal import Decimal

DEFAULT_TUITION_GROWTH_RATE = Decimal("0.05")
DEFAULT_LIVING_COST_GROWTH_RATE = Decimal("0.04")
DEFAULT_EMERGENCY_RESERVE_PERCENT = Decimal("0.05")
DEFAULT_EXCHANGE_RATE_USD_INR = Decimal("83.0000000000")

CALCULATION_VERSION = "1.0.0"

MONTHS_PER_YEAR = 12
DAYS_PER_YEAR_365 = 365
DAYS_PER_YEAR_360 = 360

MAX_LOAN_TENURE_MONTHS = 360
MIN_LOAN_TENURE_MONTHS = 1
MAX_LOAN_AMOUNT = Decimal("100000000")
MIN_LOAN_AMOUNT = Decimal("1000")

SCENARIO_DEFAULTS = {
    "optimistic": {
        "tuition_growth_adjustment": Decimal("-0.02"),
        "living_cost_adjustment": Decimal("-0.01"),
        "salary_adjustment": Decimal("0.15"),
        "employment_delay_months": -3,
        "fx_rate_adjustment": Decimal("-0.05"),
        "interest_rate_adjustment": Decimal("-0.01"),
    },
    "expected": {
        "tuition_growth_adjustment": Decimal("0"),
        "living_cost_adjustment": Decimal("0"),
        "salary_adjustment": Decimal("0"),
        "employment_delay_months": 0,
        "fx_rate_adjustment": Decimal("0"),
        "interest_rate_adjustment": Decimal("0"),
    },
    "stress": {
        "tuition_growth_adjustment": Decimal("0.05"),
        "living_cost_adjustment": Decimal("0.04"),
        "salary_adjustment": Decimal("-0.20"),
        "employment_delay_months": 6,
        "fx_rate_adjustment": Decimal("0.10"),
        "interest_rate_adjustment": Decimal("0.02"),
    },
}

CURRENCY_DECIMALS = {
    "USD": 2,
    "INR": 2,
    "EUR": 2,
    "GBP": 2,
    "JPY": 0,
    "KWD": 3,
    "BHD": 3,
    "OMR": 3,
    "JOD": 3,
}

EXPENSE_CATEGORIES = [
    "tuition",
    "living_expenses",
    "insurance",
    "travel",
    "visa_fees",
    "books_supplies",
    "emergency_reserve",
    "one_time_fees",
]

LIVING_EXPENSE_CATEGORIES = [
    "accommodation",
    "food",
    "transport",
    "utilities",
    "personal",
    "healthcare",
    "entertainment",
]

INTEREST_ACCRUAL_METHODS = [
    "simple",
    "monthly_compounding",
    "daily_compounding",
]

CAPITALIZATION_METHODS = [
    "none",
    "at_moratorium_end",
    "quarterly",
    "monthly",
]

INTEREST_TYPES = [
    "fixed",
    "floating",
    "hybrid",
]

VERIFICATION_STATUSES = [
    "verified",
    "unverified",
    "outdated",
    "estimated",
]
