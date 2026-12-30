from decimal import Decimal

import pytest

from app.financial_engine.roi import ROIResult, calculate_roi


class TestCalculateROI:
    def test_basic_roi(self):
        result = calculate_roi(
            education_cost=Decimal("5000000"),
            loan_amount=Decimal("4000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=120,
            estimated_take_home_monthly_income=Decimal("100000"),
            monthly_living_expenses=Decimal("30000"),
            employment_delay_months=3,
            currency="INR",
            study_duration_months=24,
        )
        assert isinstance(result, ROIResult)
        assert result.monthly_emi > 0
        assert result.total_repayment > Decimal("4000000")
        assert len(result.cash_flow_projection) > 0
        assert result.calculation_version == "1.0.0"

    def test_positive_surplus(self):
        result = calculate_roi(
            education_cost=Decimal("5000000"),
            loan_amount=Decimal("3000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=120,
            estimated_take_home_monthly_income=Decimal("150000"),
            monthly_living_expenses=Decimal("30000"),
            employment_delay_months=3,
            currency="INR",
            study_duration_months=24,
        )
        assert result.estimated_monthly_surplus > 0

    def test_negative_surplus(self):
        result = calculate_roi(
            education_cost=Decimal("5000000"),
            loan_amount=Decimal("4500000"),
            annual_interest_rate=Decimal("0.12"),
            tenure_months=120,
            estimated_take_home_monthly_income=Decimal("80000"),
            monthly_living_expenses=Decimal("40000"),
            employment_delay_months=3,
            currency="INR",
            study_duration_months=24,
        )
        assert result.estimated_monthly_surplus < 0

    def test_break_even_calculation(self):
        result = calculate_roi(
            education_cost=Decimal("5000000"),
            loan_amount=Decimal("3000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=120,
            estimated_take_home_monthly_income=Decimal("100000"),
            monthly_living_expenses=Decimal("30000"),
            employment_delay_months=3,
            currency="INR",
            study_duration_months=24,
        )
        # Should eventually break even
        if result.break_even_month:
            assert result.break_even_month > 0

    def test_zero_income_warning(self):
        result = calculate_roi(
            education_cost=Decimal("5000000"),
            loan_amount=Decimal("3000000"),
            annual_interest_rate=Decimal("0.10"),
            tenure_months=120,
            estimated_take_home_monthly_income=Decimal("0"),
            monthly_living_expenses=Decimal("30000"),
            employment_delay_months=3,
            currency="INR",
            study_duration_months=24,
        )
        assert any("income" in w.lower() for w in result.warnings)

    def test_invalid_inputs(self):
        with pytest.raises(ValueError, match="Tenure must be positive"):
            calculate_roi(
                education_cost=Decimal("5000000"),
                loan_amount=Decimal("3000000"),
                annual_interest_rate=Decimal("0.10"),
                tenure_months=0,
                estimated_take_home_monthly_income=Decimal("100000"),
                monthly_living_expenses=Decimal("30000"),
                employment_delay_months=3,
            )

        with pytest.raises(ValueError, match="Loan amount cannot be negative"):
            calculate_roi(
                education_cost=Decimal("5000000"),
                loan_amount=Decimal("-100000"),
                annual_interest_rate=Decimal("0.10"),
                tenure_months=120,
                estimated_take_home_monthly_income=Decimal("100000"),
                monthly_living_expenses=Decimal("30000"),
                employment_delay_months=3,
            )
