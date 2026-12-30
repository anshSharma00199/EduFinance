> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# Financial Formulas Reference

This document describes all mathematical formulas used in the EduFinance AI financial engine. All calculations use Python `Decimal` with explicit precision handling.

## Notation

| Symbol | Meaning |
|--------|---------|
| P | Principal amount |
| r | Annual interest rate (decimal, e.g., 0.10 for 10%) |
| r_m | Monthly interest rate (r/12) |
| n | Number of periods (months) |
| t | Time in years |
| g | Annual growth rate (decimal) |
| i | Annual inflation rate (decimal) |
| E | Exchange rate (quote/base, e.g., 83 INR/USD) |
| T_y | Tuition in year y |
| L_y | Living cost in year y |
| EMI | Equated Monthly Installment |

---

## 1. Tuition Projection

### Annual Compounding Growth
For each academic year y (0-indexed):

```
T_y = T_0 × (1 + g)^y
```

Where:
- T_0 = Initial annual tuition (base year)
- g = Annual tuition growth rate (decimal)
- y = Completed academic years (0, 1, 2, ...)

### Semester-wise Projection
For semester billing (2 payments per year):

```
Semester Amount = T_y / 2
```

Paid at start of each semester (typically August and January).

### Quarterly Projection
For quarterly billing (4 payments per year):

```
Quarter Amount = T_y / 4
```

### Monthly Projection
For monthly billing:

```
Monthly Amount = T_y / 12
```

### Total Tuition Cost
Sum of all projected payments over the program duration:

```
Total Tuition = Σ(T_y for each billing period)
```

---

## 2. Living Cost Projection

### Annual Compounding Inflation
For each year y:

```
L_y = L_0 × (1 + i)^y
```

Where:
- L_0 = Initial monthly living cost
- i = Annual living cost inflation rate (decimal)
- y = Year index (0, 1, 2, ...)

### Annual Living Cost
```
Annual Living Cost_y = L_y × months_in_year
```

Default `months_in_year = 12` for full-time programs.

### Total Living Cost
```
Total Living Cost = Σ(Annual Living Cost_y for y = 0 to duration_years-1)
```

---

## 3. Currency Conversion

### Convention
Exchange rate E represents: `1 base_currency = E quote_currency`

For USD→INR: `E = 83` means `1 USD = 83 INR`

### Conversion Formula
```
Converted Amount = Original Amount × E
```

### Preserved Metadata
Every conversion preserves:
- Original amount and currency
- Converted amount and display currency
- Exchange rate used
- Rate observation date
- Rate provider

---

## 4. Total Education Cost

### Components
```
Total Cost = Tuition + Living Expenses + Insurance + Travel + Visa + Books + Emergency Reserve + One-time Fees
```

### Emergency Reserve
```
Emergency Reserve = Subtotal × Reserve Percentage
```

Where Subtotal = Sum of all other cost components before reserve.

### Default Reserve Percentage
5% (0.05) of subtotal, configurable per calculation.

---

## 5. Funding Gap

### Confirmed Funding
```
Confirmed Funding = Savings + Family Contribution + Confirmed Scholarships
```

### Funding Gap
```
Funding Gap = max(0, Total Cost - Confirmed Funding)
```

### Surplus
```
Surplus = max(0, Confirmed Funding - Total Cost)
```

**Important**: Funding gap is never negative. Surplus is tracked separately.

---

## 6. Loan Disbursement Model

### Multiple Disbursements
Loan principal P disbursed in k installments:

```
P = Σ(D_i for i = 1 to k)
```

Each disbursement D_i has:
- Amount
- Disbursement date
- Interest start date (typically same as disbursement date)
- Applicable interest rate

### Equal Disbursements
If not specified, equal disbursements assumed:

```
D_i = P / k
```

---

## 7. Interest Accrual

### Simple Interest (During Moratorium)
For principal P, annual rate r, days d, day count convention D:

```
Interest = P × r × d / D
```

Default: `D = 365` (actual/365)

### Monthly Compounding
For principal P, monthly rate r_m, months m:

```
Interest = P × [(1 + r_m)^m - 1]
```

Where `r_m = r / 12`

### Daily Compounding
For principal P, daily rate r_d, days d:

```
Interest = P × [(1 + r_d)^d - 1]
```

Where `r_d = r / 365`

---

## 8. Moratorium Interest Capitalization

### Methods

#### None (Interest Paid Separately)
```
Capitalized Interest = 0
Repayment Principal = Original Principal
```

#### At Moratorium End (Full Capitalization)
```
Capitalized Interest = Total Accrued Interest During Moratorium
Repayment Principal = Original Principal + Capitalized Interest
```

#### Monthly Capitalization
Interest compounded monthly during moratorium:
```
Capitalized Interest = Σ[P_i × ((1 + r_m)^m_i - 1)]
```
Where P_i = disbursement amount, m_i = months from disbursement to moratorium end

#### Quarterly Capitalization
```
Capitalized Interest = Σ[P_i × ((1 + r_q)^q_i - 1)]
```
Where `r_q = r/4`, `q_i = quarters`

---

## 9. EMI Calculation

### Standard Reducing Balance
For repayment principal P, annual rate r, tenure n months:

```
EMI = P × r_m × (1 + r_m)^n / [(1 + r_m)^n - 1]
```

Where `r_m = r / 12`

### Zero Interest
```
EMI = P / n
```

### Total Interest
```
Total Interest = EMI × n - P
```

### Total Repayment
```
Total Repayment = EMI × n
```

---

## 10. Amortization Schedule

### Month-by-Month Calculation
For each period i = 1 to n:

```
Opening Balance_i = Closing Balance_{i-1}
Interest_i = Opening Balance_i × r_m
Principal_i = EMI - Interest_i
Closing Balance_i = Opening Balance_i - Principal_i
```

### Final Period Adjustment
In the last period, principal component is adjusted to bring closing balance to exactly zero:

```
Principal_n = Opening Balance_n
EMI_n = Interest_n + Principal_n
Closing Balance_n = 0
```

### Validation Rules
1. Σ(Principal_i) = Repayment Principal (within rounding)
2. Closing Balance_i ≥ 0 for all i
3. Interest_i ≥ 0 for r ≥ 0
4. Schedule length = n periods
5. Final Closing Balance = 0 (within currency precision)

---

## 11. ROI Analysis

### Monthly Cash Flow
For each month after employment:

```
Net Cash Flow = Take-home Income - Living Expenses - EMI
```

### Study Period (Months 1 to S)
```
Income = 0
Living Expenses = 0 (assumed covered by savings/family)
EMI = 0 (moratorium)
Net Cash Flow = 0
```

### Job Search Period (Months S+1 to S+J)
```
Income = 0
Living Expenses = Monthly Living Expenses
EMI = Monthly EMI
Net Cash Flow = -Living Expenses - EMI
```

### Employment Period (Months S+J+1 onwards)
```
Income = Estimated Take-home Monthly Income
Living Expenses = Monthly Living Expenses × (1 + expense_inflation)^years
EMI = Monthly EMI (until loan repaid)
Net Cash Flow = Income - Living Expenses - EMI
```

### Cumulative Cash Flow
```
Cumulative_t = Σ(Net Cash Flow_i for i = 1 to t)
```

### Break-even Month
First month t where `Cumulative_t ≥ 0` after employment starts.

---

## 12. Scenario Simulation

### Adjustment Application
For each scenario, base parameters are adjusted:

```
Adjusted Value = Base Value × (1 + Adjustment)  [for rates]
Adjusted Value = Base Value + Adjustment        [for absolute values]
```

### Scenario Definitions

#### Optimistic
| Parameter | Adjustment |
|-----------|------------|
| Tuition Growth | -2% points |
| Living Cost Inflation | -1% points |
| Salary | +15% |
| Employment Delay | -3 months |
| FX Rate | -5% (favorable) |
| Interest Rate | -1% point |

#### Expected
| Parameter | Adjustment |
|-----------|------------|
| All | 0 (baseline) |

#### Stress
| Parameter | Adjustment |
|-----------|------------|
| Tuition Growth | +5% points |
| Living Cost Inflation | +4% points |
| Salary | -20% |
| Employment Delay | +6 months |
| FX Rate | +10% (adverse) |
| Interest Rate | +2% points |

### Full Recalculation
Each scenario triggers complete recalculation of:
1. Education cost with adjusted growth rates
2. Funding gap with adjusted exchange rate
3. Loan EMI with adjusted interest rate
4. ROI with adjusted salary, expenses, employment delay
5. All outputs regenerated from adjusted inputs

---

## 13. Precision and Rounding

### Internal Precision
- All intermediate calculations: 28 decimal places (Decimal default)
- No rounding during computation

### Display Rounding
- Monetary amounts: Currency-specific (2 decimals for INR/USD, 0 for JPY, 3 for KWD)
- Interest rates: 6 decimal places (0.000001)
- Percentages: 6 decimal places
- Exchange rates: 10 decimal places

### Rounding Mode
`ROUND_HALF_UP` for all display values

### Final Balance Tolerance
Amortization final balance: < 0.01 in display currency

---

## 14. Day Count Conventions

| Convention | Denominator | Usage |
|------------|-------------|-------|
| Actual/365 | 365 | Default for education loans |
| Actual/360 | 360 | Some commercial loans |
| 30/360 | 360 | Corporate bonds |

Default: **Actual/365** (365 days per year)

---

## 15. Example Calculation Walkthrough

### Inputs
- Course: MS Computer Science, 24 months
- Base Tuition: $50,000/year
- Tuition Growth: 5%
- Monthly Living: $1,500
- Living Inflation: 4%
- Exchange Rate: 83 INR/USD
- Display Currency: INR
- Savings: ₹10,00,000
- Family: ₹5,00,000
- Scholarship: ₹2,00,000
- Loan Rate: 10%
- Tenure: 120 months

### Step 1: Tuition Projection
- Year 1: $50,000 × 1.05^0 = $50,000
- Year 2: $50,000 × 1.05^1 = $52,500
- Total Tuition: $102,500

### Step 2: Living Cost Projection
- Year 1: $1,500 × 12 = $18,000
- Year 2: $1,500 × 1.04 × 12 = $18,720
- Total Living: $36,720

### Step 3: Currency Conversion (83 INR/USD)
- Tuition: $102,500 × 83 = ₹85,07,500
- Living: $36,720 × 83 = ₹30,47,760

### Step 4: Other Costs
- Insurance: $1,000 × 2 × 83 = ₹1,66,000
- Travel: ₹1,00,000
- Visa: ₹15,000
- Books: $500 × 2 × 83 = ₹83,000

### Step 5: Subtotal
₹85,07,500 + ₹30,47,760 + ₹1,66,000 + ₹1,00,000 + ₹15,000 + ₹83,000 = ₹1,20,19,260

### Step 6: Emergency Reserve (5%)
₹1,20,19,260 × 0.05 = ₹6,00,963

### Step 7: Total Cost
₹1,20,19,260 + ₹6,00,963 = **₹1,26,20,223**

### Step 8: Funding Gap
- Savings: ₹10,00,000
- Family: ₹5,00,000
- Scholarship: ₹2,00,000
- Confirmed: ₹17,00,000
- Gap: ₹1,26,20,223 - ₹17,00,000 = **₹1,09,20,223**

### Step 9: EMI Calculation
- Principal: ₹1,09,20,223
- Rate: 10% annually → 0.8333% monthly
- Tenure: 120 months
- EMI = ₹1,09,20,223 × 0.008333 × (1.008333)^120 / [(1.008333)^120 - 1]
- EMI = **₹1,44,388/month**

### Step 10: Total Repayment
- Total = ₹1,44,388 × 120 = **₹1,73,26,560**
- Interest = ₹1,73,26,560 - ₹1,09,20,223 = **₹64,06,337**

### Step 11: ROI (Income ₹1,50,000, Expenses ₹50,000, Delay 3 months)
- Monthly Surplus = ₹1,50,000 - ₹50,000 - ₹1,44,388 = **-₹44,388** (deficit)
- Break-even: After loan repayment (120 months post-employment)

---

## 16. Formula Implementation Notes

### Python Decimal Usage
```python
from decimal import Decimal, getcontext, ROUND_HALF_UP

getcontext().prec = 28
getcontext().rounding = ROUND_HALF_UP

# Always use string constructor
rate = Decimal("0.10")  # Not Decimal(0.10)
amount = Decimal("1000000.0000")
```

### Quantization
```python
def quantize_money(value: Decimal, currency: str) -> Decimal:
    precision = {
        "USD": Decimal("0.01"),
        "INR": Decimal("0.01"),
        "JPY": Decimal("1"),
        "KWD": Decimal("0.001"),
    }.get(currency, Decimal("0.01"))
    return value.quantize(precision, rounding=ROUND_HALF_UP)
```

### Power Operations
```python
# Use Decimal exponentiation
one_plus_r = Decimal("1") + monthly_rate
factor = one_plus_r ** tenure_months  # Decimal power
emi = principal * monthly_rate * factor / (factor - Decimal("1"))
```

### Avoid Float Contamination
- Never mix float and Decimal
- Use string literals for all constants
- Validate inputs reject float
- JSON serialization: use string for monetary fields