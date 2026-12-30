> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# Data Sources Documentation

## Overview

All financial data in EduFinance AI is sourced from verified primary sources with full provenance tracking. Each data point includes source reference, verification status, and validity dates.

## Source Classification

### Trust Levels
| Level | Description | Examples |
|-------|-------------|----------|
| **Official** | Primary source from authoritative entity | University registrar, central bank, government portal |
| **Verified** | Secondary source cross-checked with primary | Verified aggregator, official partner site |
| **Estimated** | Derived or modeled from available data | Cost of living estimates, inflation projections |

### Source Types
| Type | Description | Verification Approach |
|------|-------------|----------------------|
| `university_official` | University website, registrar, financial aid office | Direct URL to official page |
| `lender_official` | Bank/NBFC website, loan product page | Direct URL to official product page |
| `government` | Central bank, education ministry, visa portal | Official .gov/.nic.in domains |
| `third_party` | Aggregators (Numbeo, College Board, etc.) | Cross-referenced with primary |
| `estimated` | Internal modeling/extrapolation | Clearly labeled as estimate |

---

## University Data

### Tuition Fees
| University | Source URL | Last Verified | Verification Status |
|------------|------------|---------------|---------------------|
| MIT | https://studentfinancialservices.mit.edu/tuition-and-fees | 2024-01-15 | Official |
| Stanford | https://studentaffairs.stanford.edu/tuition | 2024-01-15 | Official |
| UC Berkeley | https://registrar.berkeley.edu/tuition-fees | 2024-01-15 | Official |
| CMU | https://www.cmu.edu/hub/tuition.html | 2024-01-15 | Official |
| Georgia Tech | https://www.bursar.gatech.edu/tuition-fees | 2024-01-15 | Official |
| UIUC | https://registrar.illinois.edu/tuition-fees | 2024-01-15 | Official |
| UT Austin | https://tuition.utexas.edu/ | 2024-01-15 | Official |
| Purdue | https://www.purdue.edu/bursar/tuition/ | 2024-01-15 | Official |
| UMich | https://ro.umich.edu/tuition-residency/tuition-fees | 2024-01-15 | Official |
| Texas A&M | https://studentbusiness.tamu.edu/tuition/ | 2024-01-15 | Official |

**Notes**:
- All tuition data is for 2024-25 academic year
- Graduate program rates (not undergraduate)
- International student rates where differentiated
- Fees include mandatory fees but exclude optional fees
- Source records linked to each tuition record

### Program Information
- Degree types, durations, fields from official program pages
- Verified against university graduate catalogs
- STEM designation verified for OPT eligibility

---

## Living Cost Data

### Primary Source
**Numbeo Cost of Living Database**
- URL: https://www.numbeo.com/cost-of-living/
- Accessed: 2024-01-15
- Trust Level: Estimated (crowdsourced, cross-referenced)

### Cities Covered
| City | University | Data Points |
|------|------------|-------------|
| Cambridge, MA | MIT | Rent, food, transport, utilities |
| Stanford, CA | Stanford | Rent, food, transport, utilities |
| Berkeley, CA | UC Berkeley | Rent, food, transport, utilities |
| Pittsburgh, PA | CMU | Rent, food, transport, utilities |
| Atlanta, GA | Georgia Tech | Rent, food, transport, utilities |
| Urbana-Champaign, IL | UIUC | Rent, food, transport, utilities |
| Austin, TX | UT Austin | Rent, food, transport, utilities |
| West Lafayette, IN | Purdue | Rent, food, transport, utilities |
| Ann Arbor, MI | UMich | Rent, food, transport, utilities |
| College Station, TX | Texas A&M | Rent, food, transport, utilities |

### Categories
| Category | Description | Accommodation Types |
|----------|-------------|---------------------|
| Accommodation | Rent for housing | On-campus, Off-campus shared, Off-campus private |
| Food | Groceries + dining out | All |
| Transport | Public transit, occasional rideshare | All |
| Utilities | Electricity, water, internet, phone | Off-campus only |
| Personal | Clothing, entertainment, misc | All |
| Healthcare | Insurance co-pays, prescriptions | All |

### Verification Status
- **Estimated**: All living cost data marked as "estimated"
- Based on Numbeo aggregates (100+ contributors per city)
- Cross-referenced with university housing office estimates where available
- Updated annually; validity period: 1 year from retrieval

---

## Education Loan Data

### Lenders and Products (India)

| Lender | Product | Source URL | Last Verified | Status |
|--------|---------|------------|---------------|--------|
| State Bank of India | SBI Student Loan Scheme | https://www.sbi.co.in/web/personal-banking/loans/education-loan | 2024-01-10 | Official |
| HDFC Bank | HDFC Education Loan | https://www.hdfcbank.com/personal/borrow/education-loan | 2024-01-10 | Official |
| ICICI Bank | ICICI Bank Education Loan | https://www.icicibank.com/personal-banking/loans/education-loan | 2024-01-10 | Official |
| Axis Bank | Axis Bank Education Loan | https://www.axisbank.com/retail/loans/education-loan | 2024-01-10 | Official |
| Punjab National Bank | PNB Udaan Education Loan | https://www.pnbindia.in/education-loan.html | 2024-01-10 | Official |

### Terms Verified (as of 2024-01-10)

| Lender | Rate Range | Type | Processing Fee | Moratorium | Tenure | Collateral |
|--------|------------|------|----------------|------------|--------|------------|
| SBI | 9.15% - 11.15% | Floating | ₹10,000 | 12 months | 15 years | > ₹7.5L |
| HDFC | 9.50% - 13.50% | Floating | ₹15,000 | 12 months | 15 years | > ₹7.5L |
| ICICI | 9.85% - 12.75% | Floating | ₹10,000 | 6 months | 10 years | > ₹7.5L |
| Axis | 10.25% - 14.00% | Floating | ₹15,000 | 12 months | 15 years | > ₹7.5L |
| PNB | 9.25% - 11.75% | Floating | ₹5,000 | 12 months | 15 years | > ₹7.5L |

**Notes**:
- All rates are floating (linked to MCLR/RLLR)
- Processing fees include GST
- Moratorium = course period + 6-12 months
- Collateral typically required for loans above ₹7.5 lakhs
- Co-applicant (parent/guardian) mandatory
- Terms subject to change; verify with lender before applying

### Interest Accrual & Capitalization
Based on RBI guidelines and lender documentation:
- **During Moratorium**: Simple interest accrues on disbursed amounts
- **Capitalization**: At moratorium end, accrued interest added to principal
- **Repayment**: Reducing balance EMI on capitalized principal
- **Prepayment**: No penalty after moratorium (per RBI guidelines)

---

## Exchange Rates

### Source
**Manual Input with Provider Reference**
- No automatic FX API in MVP
- Users provide rate with date and provider
- Default suggestion: RBI reference rate or major bank card rate

### Conventions
- Rate format: `1 USD = X INR` (base=USD, quote=INR)
- Precision: 10 decimal places
- Date: Rate observation date (not fetch date)

### Recommended Sources
| Provider | URL | Update Frequency |
|----------|-----|------------------|
| RBI Reference Rate | https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx | Daily |
| SBI Card Rate | https://www.sbi.co.in/web/personal-banking/forex | Daily |
| HDFC Card Rate | https://www.hdfcbank.com/personal/bank/forex | Daily |
| XE.com | https://www.xe.com/currencyconverter | Real-time |
| OANDA | https://www.oanda.com/currency/converter | Real-time |

---

## Scholarships

### Sources
| Scholarship | Source | URL | Verification |
|-------------|--------|-----|--------------|
| Fulbright-Nehru | USIEF | https://www.usief.org.in/ | Official |
| Inlaks Scholarship | Inlaks Foundation | https://inlaksfoundation.org/ | Official |
| KC Mahindra | KC Mahindra Trust | https://www.kcmahindra.org/ | Official |
| Narotam Sekhsaria | Narotam Sekhsaria Foundation | https://narotamseksaria.org/ | Official |
| JN Tata Endowment | JN Tata Endowment | https://www.jntataendowment.org/ | Official |

**Note**: Scholarship data is for reference only. Amounts, eligibility, and deadlines change annually. Always verify on official website before applying.

---

## Data Quality & Limitations

### Known Limitations
1. **Tuition**: Only 2024-25 rates available; historical trends not modeled
2. **Living Costs**: Estimated from crowdsourced data; actual costs vary significantly by lifestyle
3. **Loan Terms**: Subject to change; verification date provided for each term
4. **Exchange Rates**: Manual input only; no real-time API
5. **Scholarships**: Not exhaustive; only major Indian scholarships listed
6. **Employment/Salary**: No guaranteed outcomes; user-provided assumptions only

### Update Schedule
| Data Type | Frequency | Process |
|-----------|-----------|---------|
| Tuition | Annual (Jan) | Manual verification from university sites |
| Loan Terms | Quarterly | Automated check + manual verification |
| Living Costs | Annual | Numbeo data refresh |
| Exchange Rates | Per Calculation | User input with provider reference |
| Scholarships | Annual | Manual verification |

### Provenance Tracking
Every data point includes:
- `source_record_id` linking to `source_records` table
- `verification_status` (verified/unverified/outdated/estimated)
- `retrieved_at` timestamp
- `valid_from` / `valid_until` dates
- `evidence_reference` for specific page/section

---

## Citation Format

When using EduFinance AI data, cite as:

```
EduFinance AI Financial Assessment
Source: [Original Source Name], [Source URL]
Retrieved: [Date]
Verification: [Status]
Calculation Version: 1.0.0
```

Example:
```
EduFinance AI Financial Assessment for MIT MS Computer Science
Source: MIT Student Financial Services, https://studentfinancialservices.mit.edu/tuition-and-fees
Retrieved: 2024-01-15
Verification: Official
Calculation Version: 1.0.0
```

---

## Disclaimer

**All data is for informational and planning purposes only.**
- EduFinance AI does not guarantee accuracy of third-party data
- Loan terms, tuition fees, and living costs are subject to change
- Always verify current information on official sources before making financial decisions
- EduFinance AI is not a financial advisor, lender, or educational consultant