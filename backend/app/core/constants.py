from decimal import Decimal

CURRENCY_PRECISION = {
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

DEFAULT_CURRENCY_PRECISION = 2

DECIMAL_PRECISION_MONETARY = Decimal("0.0001")
DECIMAL_PRECISION_RATE = Decimal("0.000001")
DECIMAL_PRECISION_PERCENTAGE = Decimal("0.000001")

MAX_LOAN_TENURE_MONTHS = 360
MIN_LOAN_TENURE_MONTHS = 1
MAX_LOAN_AMOUNT = Decimal("100000000")
MIN_LOAN_AMOUNT = Decimal("1000")

DEFAULT_TUITION_GROWTH_RATE = Decimal("0.05")
DEFAULT_LIVING_COST_GROWTH_RATE = Decimal("0.04")
DEFAULT_EMERGENCY_RESERVE_PERCENT = Decimal("0.05")

CALCULATION_VERSION = "1.0.0"

VERIFICATION_STATUS_CHOICES = [
    "verified",
    "unverified",
    "outdated",
    "estimated",
]

INTEREST_TYPE_CHOICES = [
    "fixed",
    "floating",
    "hybrid",
]

INTEREST_ACCRUAL_CHOICES = [
    "simple",
    "monthly_compounding",
    "daily_compounding",
]

CAPITALIZATION_CHOICES = [
    "none",
    "at_moratorium_end",
    "quarterly",
    "monthly",
]

FEE_CATEGORY_CHOICES = [
    "tuition",
    "living_expenses",
    "insurance",
    "travel",
    "visa_fees",
    "books_supplies",
    "emergency_reserve",
    "one_time_fees",
]

EXPENSE_CATEGORY_CHOICES = [
    "accommodation",
    "food",
    "transport",
    "utilities",
    "personal",
    "healthcare",
    "entertainment",
]

DAY_COUNT_DENOMINATORS = [360, 365]

SCENARIO_NAMES = ["optimistic", "expected", "stress"]

DEFAULT_STRESS_ADJUSTMENTS = {
    "tuition_growth_adjustment": Decimal("0.05"),
    "living_cost_adjustment": Decimal("0.04"),
    "salary_adjustment": Decimal("-0.20"),
    "employment_delay_months": 6,
    "fx_rate_adjustment": Decimal("0.10"),
    "interest_rate_adjustment": Decimal("0.02"),
}
