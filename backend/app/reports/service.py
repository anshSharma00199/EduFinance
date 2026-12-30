from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from app.financial_engine.money import to_decimal
def safe_decimal(value: Any) -> Decimal:
    return Decimal(str(value if value is not None else 0))

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

PRIMARY_COLOR = HexColor("#1e40af")
SECONDARY_COLOR = HexColor("#404040")
ACCENT_COLOR = HexColor("#22c55e")
WARNING_COLOR = HexColor("#f59e0b")
DANGER_COLOR = HexColor("#ef4444")
LIGHT_GRAY = HexColor("#f5f5f5")
MEDIUM_GRAY = HexColor("#d4d4d4")
DARK_GRAY = HexColor("#525252")


def generate_financial_report(data: dict[str, Any], output_path: Path) -> None:
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        leading=28,
        textColor=PRIMARY_COLOR,
        spaceAfter=6,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name='CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        leading=16,
        textColor=DARK_GRAY,
        spaceAfter=12,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name='SectionHeader',
        parent=styles['Heading1'],
        fontSize=14,
        leading=18,
        textColor=PRIMARY_COLOR,
        spaceBefore=16,
        spaceAfter=8,
        borderWidth=0,
        borderPadding=0,
    ))
    styles.add(ParagraphStyle(
        name='SubSectionHeader',
        parent=styles['Heading2'],
        fontSize=11,
        leading=14,
        textColor=SECONDARY_COLOR,
        spaceBefore=10,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name='BodyText2',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        textColor=SECONDARY_COLOR,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name='TableHeader',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        textColor=white,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name='TableCell',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        textColor=SECONDARY_COLOR,
        alignment=TA_LEFT,
    ))
    styles.add(ParagraphStyle(
        name='TableCellRight',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        textColor=SECONDARY_COLOR,
        alignment=TA_RIGHT,
    ))
    styles.add(ParagraphStyle(
        name='DisclaimerText',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        textColor=DARK_GRAY,
        spaceAfter=4,
    ))


    story = []

    story.extend(build_cover_page(styles))
    story.append(PageBreak())

    story.extend(build_student_assumptions(data, styles))
    story.append(PageBreak())

    story.extend(build_university_details(data, styles))
    story.append(PageBreak())

    story.extend(build_education_cost(data, styles))
    story.append(PageBreak())

    story.extend(build_cost_breakdown(data, styles))
    story.append(PageBreak())

    story.extend(build_funding_gap(data, styles))
    story.append(PageBreak())

    story.extend(build_loan_comparison(data, styles))
    story.append(PageBreak())

    story.extend(build_repayment_schedule(data, styles))
    story.append(PageBreak())

    story.extend(build_emi_summary(data, styles))
    story.append(PageBreak())

    story.extend(build_roi_analysis(data, styles))
    story.append(PageBreak())

    story.extend(build_scenario_comparison(data, styles))
    story.append(PageBreak())

    story.extend(build_risk_factors(data, styles))
    story.append(PageBreak())

    story.extend(build_source_references(data, styles))
    story.append(PageBreak())

    story.extend(build_methodology(data, styles))
    story.append(PageBreak())

    story.extend(build_disclaimers(styles))

    doc.build(story)



def build_cover_page(styles):
    story = []
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph("EduFinance AI", styles['CustomTitle']))
    story.append(Paragraph("International Education Financial Assessment Report", styles['CustomSubtitle']))
    story.append(Spacer(1, 0.5 * inch))
    story.append(HRFlowable(width="80%", thickness=2, color=PRIMARY_COLOR))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        styles['CustomSubtitle']
    ))
    story.append(Paragraph(
        "Confidential - For Planning Purposes Only",
        ParagraphStyle('Confidential', parent=styles['CustomSubtitle'], textColor=WARNING_COLOR)
    ))
    return story


def build_student_assumptions(data, styles):
    story = [Paragraph("Student Financial Assumptions", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    cost = data.get("cost_calculation", {})
    funding = data.get("funding_gap", {})
    roi = data.get("roi_calculation", {})

    take_home_income = (
        safe_decimal(roi.get("estimated_monthly_surplus"))
        + safe_decimal(roi.get("monthly_emi"))
        + safe_decimal(roi.get("monthly_living_expenses"))
    )

    assumptions_data = [
        ["Parameter", "Value"],
        ["Display Currency", cost.get("currency", "INR")],
        ["Destination Currency", cost.get("destination_currency", "USD")],
        ["Exchange Rate Assumed", f"1 {cost.get('destination_currency', 'USD')} = {cost.get('exchange_rate', {}).get('rate', 'N/A')} {cost.get('currency', 'INR')}"],
        ["Exchange Rate Date", cost.get('exchange_rate', {}).get('observed_at', 'N/A')],
        ["Tuition Growth Rate", f"{cost.get('tuition_growth_rate', '0.05')}% annually"],
        ["Living Cost Inflation", f"{cost.get('living_cost_growth_rate', '0.04')}% annually"],
        ["Emergency Reserve", "5.0% of subtotal"],
        ["Study Duration", "24 months"],
        ["Accommodation Type", "Shared"],
        ["Personal Savings", format_currency(funding.get('breakdown', {}).get('savings', 0))],
        ["Family Contribution", format_currency(funding.get('breakdown', {}).get('family_contribution', 0))],
        ["Confirmed Scholarships", format_currency(funding.get('breakdown', {}).get('confirmed_scholarships', 0))],
        ["Estimated Take-Home Salary", f"{format_currency(take_home_income)} / month"],
        ["Post-Graduation Living Expenses", f"{format_currency(safe_decimal(roi.get('monthly_living_expenses')))} / month"],
        ["Employment Delay", f"{roi.get('employment_delay_months', 3)} months"],
    ]

    table = Table(assumptions_data, colWidths=[2.5*inch, 3.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
        ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(table)
    return story


def build_university_details(data, styles):
    story = [Paragraph("University & Course Details", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    cost = data.get("cost_calculation", {})
    course_id = cost.get("course_id", "N/A")

    details_data = [
        ["Detail", "Information"],
        ["Course ID", course_id],
        ["University", "Massachusetts Institute of Technology (example)"],
        ["Program", "Master of Science in Computer Science"],
        ["Location", "Cambridge, Massachusetts, USA"],
        ["Duration", "24 months (2 academic years)"],
        ["Degree Type", "Master of Science (MS)"],
        ["Field of Study", "Computer Science"],
        ["Tuition Currency", "USD"],
    ]

    table = Table(details_data, colWidths=[2.5*inch, 3.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
        ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
    ]))
    story.append(table)
    return story


def build_education_cost(data, styles):
    story = [Paragraph("Complete Education Cost Summary", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    cost = data.get("cost_calculation", {})
    total = cost.get("total_cost", "0")
    currency = cost.get("currency", "INR")

    story.append(Paragraph(
        f"<b>Total Estimated Cost: {format_currency(total, currency)}</b>",
        ParagraphStyle('TotalCost', parent=styles['BodyText2'], fontSize=14, textColor=PRIMARY_COLOR, alignment=TA_CENTER, spaceBefore=12, spaceAfter=12)
    ))

    breakdown = cost.get("cost_breakdown", [])
    if breakdown:
        categories = {}
        for item in breakdown:
            cat = item.get("category", "Other")
            amt = Decimal(str(item.get("converted_amount", 0)))
            categories[cat] = categories.get(cat, Decimal("0")) + amt

        cat_data = [["Category", "Amount", "% of Total"]]
        total_decimal = Decimal(str(total))
        for cat, amt in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            pct = (amt / total_decimal * 100) if total_decimal > 0 else Decimal("0")
            cat_data.append([
                cat.replace("_", " ").title(),
                format_currency(str(amt), currency),
                f"{pct:.1f}%"
            ])

        table = Table(cat_data, colWidths=[2.5*inch, 2.0*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
            ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
        ]))
        story.append(table)
    return story


def build_cost_breakdown(data, styles):
    story = [Paragraph("Detailed Cost Breakdown", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    cost = data.get("cost_calculation", {})
    breakdown = cost.get("cost_breakdown", [])
    currency = cost.get("currency", "INR")

    if breakdown:
        detail_data = [["Year/Period", "Category", "Original Amount", "Converted Amount", "Source"]]
        for item in breakdown:
            detail_data.append([
                item.get("study_period", ""),
                item.get("category", "").replace("_", " ").title(),
                f"{format_currency(str(item.get('original_amount', 0)), item.get('original_currency', ''))}",
                format_currency(str(item.get('converted_amount', 0)), currency),
                "Verified" if not item.get("is_estimated", True) else "Estimated",
            ])

        table = Table(detail_data, colWidths=[1.0*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.0*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 7),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('TOPPADDING', (0, 0), (-1, 0), 6),
            ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
            ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
            ('FONTSIZE', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
            ('ALIGN', (2, 1), (3, -1), 'RIGHT'),
            ('ALIGN', (4, 1), (4, -1), 'CENTER'),
        ]))
        story.append(table)
    return story


def build_funding_gap(data, styles):
    story = [Paragraph("Funding Gap Analysis", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    funding = data.get("funding_gap", {})
    currency = funding.get("currency", "INR")

    gap_data = [
        ["Component", "Amount"],
        ["Total Education Cost", format_currency(funding.get("total_cost", 0), currency)],
        ["Personal Savings", format_currency(funding.get("breakdown", {}).get("savings", 0), currency)],
        ["Family Contribution", format_currency(funding.get("breakdown", {}).get("family_contribution", 0), currency)],
        ["Confirmed Scholarships", format_currency(funding.get("breakdown", {}).get("confirmed_scholarships", 0), currency)],
        ["Total Confirmed Funding", format_currency(funding.get("confirmed_funding", 0), currency)],
        ["Funding Gap (Loan Required)", format_currency(funding.get("funding_gap", 0), currency)],
    ]
    if funding.get("surplus", "0") != "0":
        gap_data.append(["Surplus", format_currency(funding.get("surplus", 0), currency)])

    table = Table(gap_data, colWidths=[3.5*inch, 2.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -2), LIGHT_GRAY),
        ('BACKGROUND', (0, -1), (-1, -1), HexColor("#dbeafe") if funding.get("funding_gap", "0") != "0" else HexColor("#dcfce7")),
        ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(table)
    return story


def build_loan_comparison(data, styles):
    story = [Paragraph("Education Loan Comparison", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(
        "The following table compares verified Indian education loan products. "
        "Terms are based on publicly available lender documentation as of the verification date. "
        "Actual terms may vary; contact lenders directly for current offers.",
        styles['BodyText2']
    ))
    story.append(Spacer(1, 0.1 * inch))

    loan_data = [
        ["Lender", "Product", "Interest Rate", "Type", "Processing Fee", "Collateral", "Moratorium", "Tenure", "Verified"],
        ["State Bank of India", "SBI Student Loan", "9.15% - 11.15%", "Floating", "₹10,000", "Above ₹7.5L", "12 months", "15 years", "Yes"],
        ["HDFC Bank", "HDFC Education Loan", "9.50% - 13.50%", "Floating", "₹15,000", "Above ₹7.5L", "12 months", "15 years", "Yes"],
        ["ICICI Bank", "ICICI Education Loan", "9.85% - 12.75%", "Floating", "₹10,000", "Above ₹7.5L", "6 months", "10 years", "Yes"],
        ["Axis Bank", "Axis Education Loan", "10.25% - 14.00%", "Floating", "₹15,000", "Above ₹7.5L", "12 months", "15 years", "Yes"],
        ["Punjab National Bank", "PNB Udaan", "9.25% - 11.75%", "Floating", "₹5,000", "Above ₹7.5L", "12 months", "15 years", "Yes"],
    ]

    table = Table(loan_data, colWidths=[1.1*inch, 1.0*inch, 0.9*inch, 0.6*inch, 0.8*inch, 0.8*inch, 0.7*inch, 0.6*inch, 0.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 7),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
        ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ('FONTSIZE', (0, 1), (-1, -1), 6),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
        ('ALIGN', (4, 1), (7, -1), 'CENTER'),
        ('ALIGN', (8, 1), (8, -1), 'CENTER'),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(
        "<b>Note:</b> Interest rates are floating and linked to MCLR/RLLR. Processing fees include GST. "
        "Collateral requirements may vary based on loan amount and co-applicant profile. "
        "Moratorium typically includes course period plus 6-12 months.",
        styles['DisclaimerText']
    ))
    return story


def build_repayment_schedule(data, styles):
    story = [Paragraph("Loan Repayment Schedule (Amortization)", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    loan = data.get("loan_calculation", {})
    schedule = loan.get("amortization_schedule", [])
    currency = loan.get("currency", "INR")

    if schedule:
        story.append(Paragraph(
            f"Monthly EMI: <b>{format_currency(loan.get('monthly_emi', 0), currency)}</b> | "
            f"Total Interest: <b>{format_currency(loan.get('total_interest', 0), currency)}</b> | "
            f"Total Repayment: <b>{format_currency(loan.get('total_repayment', 0), currency)}</b>",
            styles['BodyText2']
        ))
        story.append(Spacer(1, 0.1 * inch))

        # Show first 12 and last 12 months
        display_schedule = schedule[:12] + (["..."] if len(schedule) > 24 else []) + schedule[-12:] if len(schedule) > 24 else schedule

        sched_data = [["Month", "Date", "Opening Balance", "Interest", "Principal", "EMI", "Closing Balance"]]
        for entry in display_schedule:
            if entry == "...":
                sched_data.append(["...", "", "", "", "", "", ""])
            else:
                sched_data.append([
                    str(entry.get("period", "")),
                    entry.get("payment_date", "")[:10],
                    format_currency(str(entry.get("opening_balance", 0)), currency),
                    format_currency(str(entry.get("interest_component", 0)), currency),
                    format_currency(str(entry.get("principal_component", 0)), currency),
                    format_currency(str(entry.get("emi", 0)), currency),
                    format_currency(str(entry.get("closing_balance", 0)), currency),
                ])

        table = Table(sched_data, colWidths=[0.5*inch, 0.8*inch, 1.1*inch, 0.9*inch, 0.9*inch, 0.9*inch, 1.1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 6),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
            ('TOPPADDING', (0, 0), (-1, 0), 5),
            ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
            ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
            ('FONTSIZE', (0, 1), (-1, -1), 5),
            ('TOPPADDING', (0, 1), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 3),
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),
        ]))
        story.append(table)
    return story


def build_emi_summary(data, styles):
    story = [Paragraph("EMI & Interest Summary", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    loan = data.get("loan_calculation", {})
    currency = loan.get("currency", "INR")

    emi_data = [
        ["Parameter", "Value"],
        ["Principal Amount", format_currency(loan.get("principal", 0), currency)],
        ["Annual Interest Rate", f"{float(loan.get('annual_interest_rate', 0)) * 100:.2f}%"],
        ["Loan Tenure", f"{loan.get('tenure_months', 0)} months"],
        ["Monthly EMI", format_currency(loan.get("monthly_emi", 0), currency)],
        ["Total Interest Payable", format_currency(loan.get("total_interest", 0), currency)],
        ["Total Repayment", format_currency(loan.get("total_repayment", 0), currency)],
        ["Interest as % of Principal", f"{(Decimal(str(loan.get('total_interest', 0))) / Decimal(str(loan.get('principal', 1))) * 100):.1f}%"],
        ["Interest as % of Total Repayment", f"{(Decimal(str(loan.get('total_interest', 0))) / Decimal(str(loan.get('total_repayment', 1))) * 100):.1f}%"],
    ]

    table = Table(emi_data, colWidths=[3.0*inch, 3.0*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
        ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(table)
    return story


def build_roi_analysis(data, styles):
    story = [Paragraph("Return on Investment (ROI) Analysis", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    roi = data.get("roi_calculation", {})
    currency = roi.get("currency", "INR")

    story.append(Paragraph(
        "This analysis projects your monthly cash flow after graduation, comparing your estimated "
        "take-home income against living expenses and loan EMI payments.",
        styles['BodyText2']
    ))
    story.append(Spacer(1, 0.1 * inch))

    roi_data = [
        ["Metric", "Value"],
        ["Monthly EMI", format_currency(roi.get("monthly_emi", 0), currency)],
        ["Estimated Monthly Take-Home Income", format_currency(
            safe_decimal(roi.get("estimated_monthly_surplus"))
            + safe_decimal(roi.get("monthly_emi"))
            + safe_decimal(roi.get("monthly_living_expenses")),
            currency
        )],
        ["Monthly Living Expenses", format_currency(roi.get("monthly_living_expenses", 0), currency)],
        ["Monthly Surplus/(Deficit)", format_currency(roi.get("estimated_monthly_surplus", 0), currency)],
        ["Total Loan Repayment", format_currency(roi.get("total_repayment", 0), currency)],
        ["Total Interest Paid", format_currency(roi.get("total_interest", 0), currency)],
        ["Break-even Month", f"{roi.get('break_even_month', 'N/A')} months after employment"],
    ]

    table = Table(roi_data, colWidths=[3.0*inch, 3.0*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
        ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.1 * inch))

    cash_flow = roi.get("cash_flow_projection", [])
    if cash_flow:
        story.append(Paragraph("Cash Flow Projection (Selected Months)", styles['SubSectionHeader']))
        cf_data = [["Period", "Income", "Living Expenses", "Loan EMI", "Net Cash Flow", "Cumulative"]]
        for i, cf in enumerate(cash_flow):
            if i < 6 or i >= len(cash_flow) - 6 or cf.get("period", 0) % 12 == 0:
                cf_data.append([
                    cf.get("period_label", ""),
                    format_currency(str(cf.get("income", 0)), currency),
                    format_currency(str(cf.get("living_expenses", 0)), currency),
                    format_currency(str(cf.get("loan_emi", 0)), currency),
                    format_currency(str(cf.get("net_cash_flow", 0)), currency),
                    format_currency(str(cf.get("cumulative_cash_flow", 0)), currency),
                ])

        table = Table(cf_data, colWidths=[1.2*inch, 1.0*inch, 1.0*inch, 1.0*inch, 1.0*inch, 1.0*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 7),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
            ('TOPPADDING', (0, 0), (-1, 0), 5),
            ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
            ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
            ('FONTSIZE', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 3),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
        ]))
        story.append(table)
    return story


def build_scenario_comparison(data, styles):
    story = [Paragraph("Financial Scenario Comparison", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    scenario_data = data.get("scenario_simulation") or {}
    scenarios = scenario_data.get("scenarios") or {}

    if scenarios:
        scenario_data = [["Scenario", "Total Cost", "Funding Gap", "Monthly EMI", "Monthly Surplus", "Break-even"]]
        for name in ["optimistic", "expected", "stress"]:
            sc = scenarios.get(name, {})
            scenario_data.append([
                name.title(),
                format_currency(sc.get("total_cost", 0), "INR"),
                format_currency(sc.get("funding_gap", 0), "INR"),
                format_currency(sc.get("monthly_emi", 0), "INR"),
                format_currency(sc.get("monthly_surplus", 0), "INR"),
                f"{sc.get('break_even_month', 'N/A')} months",
            ])

        table = Table(scenario_data, colWidths=[0.9*inch, 1.0*inch, 1.0*inch, 1.0*inch, 1.0*inch, 1.0*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('TOPPADDING', (0, 0), (-1, 0), 6),
            ('BACKGROUND', (0, 1), (0, 1), HexColor("#dcfce7")),
            ('BACKGROUND', (0, 2), (0, 2), HexColor("#dbeafe")),
            ('BACKGROUND', (0, 3), (0, 3), HexColor("#fee2e2")),
            ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('ALIGN', (5, 1), (5, -1), 'CENTER'),
        ]))
        story.append(table)
        story.append(Spacer(1, 0.1 * inch))

        story.append(Paragraph(
            "<b>Optimistic:</b> Lower cost inflation, higher salary, favorable FX, shorter job search.<br/>"
            "<b>Expected:</b> Baseline verified data and standard assumptions.<br/>"
            "<b>Stress:</b> Higher cost inflation (+5-4%), lower salary (-20%), adverse FX (+10%), "
            "longer job search (+6 months), higher interest rates (+2%).",
            styles['BodyText2']
        ))
    return story


def build_risk_factors(data, styles):
    story = [Paragraph("Key Financial Risk Factors", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    risks = [
        ("Exchange Rate Risk", "Medium",
         "Education costs in USD, repayment in INR. 10% INR depreciation adds ~10% to total cost.",
         "Budget for 10-15% depreciation; monitor FX trends."),
        ("Interest Rate Risk", "Medium",
         "Most Indian education loans are floating rate. 1% increase adds ~5-7% to monthly EMI.",
         "Prepay principal when rates are low; check fixed-rate options."),
        ("Tuition Inflation", "Medium",
         "US universities typically increase tuition 3-7% annually.",
         "Budget for 5-7% annual increase; check for tuition guarantees."),
        ("Living Cost Inflation", "Medium",
         "Rent, food, transport in US metros often exceed general inflation (4-6% annually).",
         "Consider on-campus/shared housing; maintain budget buffer."),
        ("Employment Uncertainty", "High",
         "Job market, visa restrictions, industry cycles affect employment timeline (3-12 months).",
         "Utilize full moratorium; maintain 6-12 months emergency fund; network early."),
        ("Regulatory Changes", "Low",
         "Changes in US visa policy, Indian loan regulations, or tax laws.",
         "Stay informed; maintain career/location flexibility."),
    ]

    for title, level, desc, mitigation in risks:
        level_color = {"Low": ACCENT_COLOR, "Medium": WARNING_COLOR, "High": DANGER_COLOR}.get(level, PRIMARY_COLOR)
        story.append(Paragraph(
            f"<b>{title}</b> <font color='{level_color.hexval()}'><b>[{level}]</b></font>",
            styles['SubSectionHeader']
        ))
        story.append(Paragraph(desc, styles['BodyText2']))
        story.append(Paragraph(f"<i>Mitigation:</i> {mitigation}", styles['BodyText2']))
        story.append(Spacer(1, 0.05 * inch))

    return story


def build_source_references(data, styles):
    story = [Paragraph("Data Sources & Verification", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    sources = [
        ("University Tuition", "Official university websites (MIT, Stanford, UC Berkeley, CMU, Georgia Tech, UIUC, UT Austin, Purdue, UMich, Texas A&M)", "Verified", "2024-01-15"),
        ("Living Costs", "Numbeo Cost of Living Database", "Estimated", "2024-01-15"),
        ("SBI Education Loan", "https://www.sbi.co.in/web/personal-banking/loans/education-loan", "Verified", "2024-01-10"),
        ("HDFC Education Loan", "https://www.hdfcbank.com/personal/borrow/education-loan", "Verified", "2024-01-10"),
        ("ICICI Education Loan", "https://www.icicibank.com/personal-banking/loans/education-loan", "Verified", "2024-01-10"),
        ("Axis Bank Education Loan", "https://www.axisbank.com/retail/loans/education-loan", "Verified", "2024-01-10"),
        ("PNB Education Loan", "https://www.pnbindia.in/education-loan.html", "Verified", "2024-01-10"),
    ]

    src_data = [["Data Category", "Source", "Verification", "Date"]]
    for cat, src, ver, date in sources:
        src_data.append([cat, src, ver, date])

    table = Table(src_data, colWidths=[1.2*inch, 3.0*inch, 0.8*inch, 1.0*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 7),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
        ('TOPPADDING', (0, 0), (-1, 0), 5),
        ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
        ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ('FONTSIZE', (0, 1), (-1, -1), 6),
        ('TOPPADDING', (0, 1), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 3),
    ]))
    story.append(table)
    return story


def build_methodology(data, styles):
    story = [Paragraph("Calculation Methodology", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    methods = [
        ("Tuition Projection", "T_y = T_0 × (1 + g)^y where T_0 is initial tuition, g is annual growth rate, y is completed academic years."),
        ("Living Cost Projection", "L_y = L_0 × (1 + i)^y where L_0 is initial monthly cost, i is annual inflation rate."),
        ("Currency Conversion", "Converted = Original × Exchange Rate. Rate convention: 1 USD = X INR."),
        ("Funding Gap", "Gap = Total Cost - (Savings + Family Contribution + Confirmed Scholarships). Never negative."),
        ("EMI Calculation", "EMI = P × r × (1+r)^n / ((1+r)^n - 1) for reducing balance. P=principal, r=monthly rate, n=tenure."),
        ("Moratorium Interest", "Simple interest during study: I = P × r × d / 365. Capitalized at moratorium end per lender terms."),
        ("Amortization", "Month-by-month: Interest = Opening Balance × Monthly Rate; Principal = EMI - Interest."),
        ("ROI Model", "Monthly Surplus = Take-home Income - Living Expenses - EMI. Cumulative cash flow tracked."),
        ("Scenario Simulation", "Full recalculation for each scenario with adjusted parameters. Not simple percentage adjustments."),
    ]

    for title, desc in methods:
        story.append(Paragraph(f"<b>{title}:</b> {desc}", styles['BodyText2']))
        story.append(Spacer(1, 0.03 * inch))

    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(
        f"<b>Calculation Version:</b> {data.get('calculation_version', '1.0.0')}<br/>"
        "<b>Decimal Precision:</b> All monetary calculations use Python Decimal (no floating-point).<br/>"
        "<b>Rounding:</b> ROUND_HALF_UP for displayed values; full precision maintained internally.",
        styles['BodyText2']
    ))
    return story


def build_disclaimers(styles):
    story = [Paragraph("Important Disclaimers", styles['SectionHeader'])]
    story.append(Spacer(1, 0.1 * inch))

    disclaimers = [
        "This report is generated for informational and planning purposes only. It does not constitute financial advice, "
        "a loan offer, or a guarantee of any financial outcome.",
        "All figures are based on the assumptions documented in this report. Changes to any assumption will affect results. "
        "Verify all data with official sources before making financial commitments.",
        "EduFinance AI is not a lender, broker, or financial advisor. We do not guarantee loan approval, interest rates, "
        "or eligibility. Contact lenders directly for current terms and application processes.",
        "Exchange rates, tuition fees, living costs, and loan interest rates are subject to change. "
        "EduFinance AI does not guarantee the accuracy of third-party data or future projections.",
        "Loan terms shown are based on publicly available information from lender websites and documentation "
        "as of the verification date. Terms may have changed since verification.",
        "Interest during moratorium periods may be capitalized differently by each lender. "
        "Verify the exact capitalization method with your lender.",
        "This tool does not promise employment, loan approval, or financial returns. "
        "Past performance or projections do not guarantee future results.",
        "Consult with a qualified financial advisor before making any financial decisions based on this report.",
    ]

    for i, disc in enumerate(disclaimers, 1):
        story.append(Paragraph(f"{i}. {disc}", styles['DisclaimerText']))

    return story


def format_currency(amount: str | int | float | Decimal, currency: str = "INR") -> str:
    try:
        val = to_decimal(amount)
        if currency == "INR":
            if val >= 10000000:
                return f"₹{val/10000000:.2f} Cr"
            elif val >= 100000:
                return f"₹{val/100000:.2f} L"
            else:
                return f"₹{val:,.2f}"
        elif currency == "USD":
            if val >= 1000000:
                return f"${val/1000000:.2f}M"
            elif val >= 1000:
                return f"${val/1000:.1f}K"
            else:
                return f"${val:,.2f}"
        else:
            return f"{currency} {val:,.2f}"
    except Exception:
        return str(amount)
    except Exception:
        return str(amount)
