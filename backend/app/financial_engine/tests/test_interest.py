from datetime import date
from decimal import Decimal

import pytest

from app.financial_engine.disbursement import Disbursement, DisbursementSchedule
from app.financial_engine.interest import (
    InterestCalculationResult,
    calculate_monthly_compounded_interest,
    calculate_moratorium_interest,
    calculate_simple_interest,
)
from app.financial_engine.loan_models import CapitalizationMethod, InterestAccrualMethod, LoanTerms


class TestCalculateSimpleInterest:
    def test_basic_calculation(self):
        interest = calculate_simple_interest(
            principal=Decimal("100000"),
            annual_rate=Decimal("0.10"),
            days=365,
            day_count=365,
        )
        assert interest == Decimal("10000.00")

    def test_half_year(self):
        interest = calculate_simple_interest(
            principal=Decimal("100000"),
            annual_rate=Decimal("0.10"),
            days=182,
            day_count=365,
        )
        assert interest == Decimal("4986.30")

    def test_zero_days(self):
        interest = calculate_simple_interest(
            principal=Decimal("100000"),
            annual_rate=Decimal("0.10"),
            days=0,
            day_count=365,
        )
        assert interest == Decimal("0")

    def test_negative_days(self):
        interest = calculate_simple_interest(
            principal=Decimal("100000"),
            annual_rate=Decimal("0.10"),
            days=-10,
            day_count=365,
        )
        assert interest == Decimal("0")


class TestCalculateMonthlyCompoundedInterest:
    def test_basic_calculation(self):
        interest = calculate_monthly_compounded_interest(
            principal=Decimal("100000"),
            monthly_rate=Decimal("0.01"),
            months=12,
        )
        assert interest == Decimal("12682.50")

    def test_zero_months(self):
        interest = calculate_monthly_compounded_interest(
            principal=Decimal("100000"),
            monthly_rate=Decimal("0.01"),
            months=0,
        )
        assert interest == Decimal("0")


class TestCalculateMoratoriumInterest:
    @pytest.fixture
    def loan_terms(self):
        return LoanTerms(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("0.10"),
            interest_type="floating",
            fixed_or_floating="floating",
            processing_fee=Decimal("10000"),
            collateral_requirement="Required",
            moratorium_months=12,
            repayment_tenure_months=120,
            interest_accrual_method=InterestAccrualMethod.SIMPLE,
            capitalization_method=CapitalizationMethod.AT_MORATORIUM_END,
            disbursements=[],
            currency="INR",
        )

    @pytest.fixture
    def disbursement_schedule(self):
        disbursements = [
            Disbursement(
                amount=Decimal("500000"),
                currency="INR",
                disbursement_date=date(2024, 1, 1),
                interest_start_date=date(2024, 1, 1),
                applicable_rate=Decimal("0.10"),
            ),
            Disbursement(
                amount=Decimal("500000"),
                currency="INR",
                disbursement_date=date(2024, 7, 1),
                interest_start_date=date(2024, 7, 1),
                applicable_rate=Decimal("0.10"),
            ),
        ]
        return DisbursementSchedule(
            disbursements=disbursements,
            total_disbursed=Decimal("1000000"),
            currency="INR",
        )

    def test_simple_accrual_at_moratorium_end(self, loan_terms, disbursement_schedule):
        result = calculate_moratorium_interest(loan_terms, disbursement_schedule)
        assert isinstance(result, InterestCalculationResult)
        assert result.total_interest > 0
        assert result.capitalized_interest == result.total_interest
        assert result.remaining_principal == loan_terms.principal + result.capitalized_interest

    def test_monthly_capitalization(self, loan_terms, disbursement_schedule):
        from dataclasses import replace
        loan_terms = replace(loan_terms, capitalization_method=CapitalizationMethod.MONTHLY)
        result = calculate_moratorium_interest(loan_terms, disbursement_schedule)
        assert result.capitalized_interest > 0
        assert result.remaining_principal == loan_terms.principal + result.capitalized_interest

    def test_no_capitalization(self, loan_terms, disbursement_schedule):
        from dataclasses import replace
        loan_terms = replace(loan_terms, capitalization_method=CapitalizationMethod.NONE)
        result = calculate_moratorium_interest(loan_terms, disbursement_schedule)
        assert result.capitalized_interest == Decimal("0")
        assert result.remaining_principal == loan_terms.principal
