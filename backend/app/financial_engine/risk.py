from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskCategory(StrEnum):
    EXCHANGE_RATE = "exchange_rate"
    INTEREST_RATE = "interest_rate"
    EMPLOYMENT = "employment"
    INCOME = "income"
    TUITION_INFLATION = "tuition_inflation"
    LIVING_COST_INFLATION = "living_cost_inflation"
    LOAN_TERMS = "loan_terms"
    REGULATORY = "regulatory"


@dataclass(frozen=True)
class RiskFactor:
    category: RiskCategory
    level: RiskLevel
    title: str
    description: str
    impact: str
    mitigation: str
    probability: str


@dataclass(frozen=True)
class RiskAssessment:
    overall_risk: RiskLevel
    factors: list[RiskFactor]
    summary: str
    recommendations: list[str]


def assess_financial_risk(
    monthly_emi: Decimal,
    monthly_income: Decimal,
    monthly_expenses: Decimal,
    total_debt: Decimal,
    loan_interest_rate: Decimal,
    loan_type: str,
    employment_probability: Decimal,
    fx_exposure: Decimal,
    years_to_repayment: int,
) -> RiskAssessment:
    factors = []

    dti_ratio = (monthly_emi + monthly_expenses) / monthly_income if monthly_income > 0 else Decimal("999")

    if dti_ratio > Decimal("0.6"):
        factors.append(RiskFactor(
            category=RiskCategory.INCOME,
            level=RiskLevel.CRITICAL,
            title="Unsustainable Debt-to-Income Ratio",
            description=f"Your EMI + living expenses ({dti_ratio * 100:.1f}% of income) exceeds 60% of take-home pay.",
            impact="High risk of default or severe financial stress",
            mitigation="Consider lower loan amount, longer tenure, or higher income assumption",
            probability="High",
        ))
    elif dti_ratio > Decimal("0.4"):
        factors.append(RiskFactor(
            category=RiskCategory.INCOME,
            level=RiskLevel.HIGH,
            title="Elevated Debt-to-Income Ratio",
            description=f"Your EMI + living expenses ({dti_ratio * 100:.1f}% of income) exceeds 40% of take-home pay.",
            impact="Limited financial flexibility, vulnerability to income shocks",
            mitigation="Build emergency fund, consider income protection insurance",
            probability="Medium",
        ))

    if loan_interest_rate > Decimal("0.12"):
        factors.append(RiskFactor(
            category=RiskCategory.INTEREST_RATE,
            level=RiskLevel.HIGH,
            title="High Interest Rate",
            description=f"Loan interest rate of {loan_interest_rate * 100:.2f}% is above 12%.",
            impact="Significantly increases total repayment amount",
            mitigation="Negotiate better rate, consider collateralized loan, prepay when possible",
            probability="High",
        ))

    if employment_probability < Decimal("0.7"):
        factors.append(RiskFactor(
            category=RiskCategory.EMPLOYMENT,
            level=RiskLevel.HIGH,
            title="Uncertain Employment Prospects",
            description=f"Estimated employment probability of {employment_probability * 100:.0f}% within 6 months of graduation.",
            impact="May struggle to make EMI payments during job search",
            mitigation="Extend moratorium if possible, maintain emergency fund, consider part-time work",
            probability="Medium",
        ))

    if fx_exposure > Decimal("0.5"):
        factors.append(RiskFactor(
            category=RiskCategory.EXCHANGE_RATE,
            level=RiskLevel.MEDIUM,
            title="Significant Foreign Exchange Exposure",
            description="Over 50% of costs in foreign currency. INR depreciation increases rupee cost.",
            impact="Loan burden in INR terms could increase substantially",
            mitigation="Consider partial hedging, monitor FX trends, budget for 10-15% depreciation",
            probability="Medium",
        ))

    if years_to_repayment > 10:
        factors.append(RiskFactor(
            category=RiskCategory.LOAN_TERMS,
            level=RiskLevel.MEDIUM,
            title="Long Repayment Horizon",
            description=f"Repayment period of {years_to_repayment} years extends well into career.",
            impact="Long-term financial commitment reduces flexibility for other goals",
            mitigation="Plan for prepayment, review annually, avoid additional debt",
            probability="High",
        ))

    overall = RiskLevel.LOW
    if any(f.level == RiskLevel.CRITICAL for f in factors):
        overall = RiskLevel.CRITICAL
    elif any(f.level == RiskLevel.HIGH for f in factors):
        overall = RiskLevel.HIGH
    elif any(f.level == RiskLevel.MEDIUM for f in factors):
        overall = RiskLevel.MEDIUM

    recommendations = [
        "Create a detailed monthly budget including all EMI payments",
        "Maintain 6-12 months of expenses as emergency fund",
        "Review loan terms annually and negotiate if possible",
        "Consider loan prepayment when receiving bonuses or salary hikes",
        "Monitor exchange rates if significant USD exposure exists",
        "Purchase adequate health and term insurance",
        "Build alternative income streams during study period if possible",
    ]

    return RiskAssessment(
        overall_risk=overall,
        factors=factors,
        summary=f"Overall financial risk assessed as {overall.value.upper()}. {len(factors)} risk factor(s) identified.",
        recommendations=recommendations,
    )


def get_default_risk_factors() -> list[RiskFactor]:
    return [
        RiskFactor(
            category=RiskCategory.EXCHANGE_RATE,
            level=RiskLevel.MEDIUM,
            title="USD/INR Exchange Rate Volatility",
            description="Education costs in USD, loan repayment in INR. INR depreciation increases effective cost.",
            impact="10% INR depreciation adds ~10% to total INR cost",
            mitigation="Budget for 10-15% depreciation, consider FX forward contracts if available",
            probability="Medium",
        ),
        RiskFactor(
            category=RiskCategory.INTEREST_RATE,
            level=RiskLevel.MEDIUM,
            title="Floating Rate Loan Risk",
            description="Most Indian education loans are floating rate linked to MCLR/RLLR. Rate hikes increase EMI.",
            impact="1% rate increase adds ~5-7% to monthly EMI",
            mitigation="Prepay principal when rates are low, check if fixed-rate option available",
            probability="Medium",
        ),
        RiskFactor(
            category=RiskCategory.TUITION_INFLATION,
            level=RiskLevel.MEDIUM,
            title="Tuition Fee Increases",
            description="US universities typically increase tuition 3-7% annually.",
            impact="Second year costs may be 5-10% higher than first year",
            mitigation="Budget for 5-7% annual increase, check if university offers tuition guarantee",
            probability="High",
        ),
        RiskFactor(
            category=RiskCategory.LIVING_COST_INFLATION,
            level=RiskLevel.MEDIUM,
            title="Cost of Living Increases",
            description="Rent, food, and transport costs in US cities often exceed general inflation.",
            impact="Living expenses may grow 4-6% annually in major metros",
            mitigation="Consider on-campus housing, shared accommodation, budget buffer",
            probability="High",
        ),
        RiskFactor(
            category=RiskCategory.EMPLOYMENT,
            level=RiskLevel.HIGH,
            title="Post-Graduation Employment Uncertainty",
            description="Job market conditions, visa restrictions, and industry cycles affect employment timeline.",
            impact="3-12 month job search delay means EMI payments without income",
            mitigation="Utilize full moratorium period, maintain emergency fund, network early",
            probability="Medium",
        ),
        RiskFactor(
            category=RiskCategory.REGULATORY,
            level=RiskLevel.LOW,
            title="Policy and Regulatory Changes",
            description="Changes in US visa policy, Indian loan regulations, or tax laws could affect financial plan.",
            impact="Potential restrictions on work authorization or loan terms",
            mitigation="Stay informed, maintain flexibility in career and location plans",
            probability="Low",
        ),
    ]
