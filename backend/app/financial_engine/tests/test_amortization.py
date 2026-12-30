from datetime import date
from decimal import Decimal

import pytest

from app.financial_engine.amortization import (
    AmortizationSchedule,
    generate_amortization_schedule,
    validate_schedule,
)


class TestGenerateAmortizationSchedule:
    def test_basic_schedule(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=12,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        assert isinstance(schedule, AmortizationSchedule)
        assert len(schedule.entries) == 12
        assert schedule.final_balance == Decimal("0")
        assert schedule.total_principal == Decimal("1000000.00")
        assert schedule.total_interest > 0

    def test_schedule_reconciliation(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=120,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        errors = validate_schedule(schedule)
        assert len(errors) == 0

    def test_opening_balance_first_period(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=12,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        assert schedule.entries[0].opening_balance == Decimal("1000000.00")

    def test_closing_balance_last_period(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=12,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        assert schedule.entries[-1].closing_balance == Decimal("0")

    def test_interest_decreasing(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=12,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        for i in range(len(schedule.entries) - 1):
            assert schedule.entries[i].interest_component >= schedule.entries[i + 1].interest_component

    def test_principal_increasing(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=12,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        for i in range(len(schedule.entries) - 1):
            assert schedule.entries[i].principal_component <= schedule.entries[i + 1].principal_component

    def test_zero_interest_schedule(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("120000"),
            annual_interest_rate=Decimal("0"),
            tenure_months=12,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        assert schedule.total_interest == Decimal("0")
        assert schedule.entries[0].emi == Decimal("10000.00")
        for entry in schedule.entries:
            assert entry.interest_component == Decimal("0")
            assert entry.principal_component == Decimal("10000.00")

    def test_invalid_tenure_raises(self):
        with pytest.raises(ValueError, match="Tenure must be positive"):
            generate_amortization_schedule(
                principal=Decimal("1000000"),
                annual_interest_rate=Decimal("0.10"),
                tenure_months=0,
                start_date=date(2024, 1, 1),
            )


class TestValidateSchedule:
    def test_valid_schedule(self):
        schedule = generate_amortization_schedule(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=12,
            start_date=date(2024, 1, 1),
            currency="INR",
        )
        errors = validate_schedule(schedule)
        assert errors == []

    def test_negative_balance_detected(self):
        # This would require a manually constructed invalid schedule
        pass
