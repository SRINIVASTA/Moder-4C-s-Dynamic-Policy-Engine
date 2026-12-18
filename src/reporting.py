from datetime import datetime
import pandas as pd
from fpdf import FPDF
from src.schemas import PolicyConfig

def generate_audit_pdf(df_evaluated: pd.DataFrame, policy: PolicyConfig) -> bytes:
    total = len(df_evaluated)
    counts = df_evaluated["Decision"].value_counts()
    app_count = int(counts.get("Approved", 0))
    app_rate = round((app_count / total) * 100, 1) if total > 0 else 0.0

    pdf = FPDF()
    pdf.add_page()

    # Header Banner
    pdf.set_fill_color(28, 40, 51)
    pdf.rect(0, 0, 210, 42, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 22)
    pdf.cell(0, 18, text="TANAKALA AI SOLUTIONS", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("helvetica", "I", 10)
    pdf.cell(0, 5, text="Enterprise 4C's Mortgage Underwriting Governance", new_x="LMARGIN", new_y="NEXT", align="C")

    # Audit Metadata
    pdf.set_text_color(0, 0, 0)
    pdf.ln(14)
    report_date = datetime.now().strftime("%d-%b-%Y | %H:%M:%S UTC")
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 8, text="MORTGAGE PORTFOLIO AUDIT SUMMARY", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", size=9)
    pdf.cell(0, 6, text=f"Policy Version: {policy.policy_id}   |   Audit Timestamp: {report_date}", new_x="LMARGIN", new_y="NEXT")
    pdf.line(10, pdf.get_y() + 2, 200, pdf.get_y() + 2)

    # KPI Summary
    pdf.ln(8)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(63, 8, text=f"Total Applications: {total}", border=1)
    pdf.cell(63, 8, text=f"Approved Loans: {app_count}", border=1)
    pdf.cell(64, 8, text=f"Approval Rate: {app_rate}%", border=1, new_x="LMARGIN", new_y="NEXT")

    # Active Policy Thresholds
    pdf.ln(6)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(0, 7, text="Active Policy Gates Applied:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", size=9)
    gates_text = (
        f"Min FICO: {policy.min_fico_score}  |  Max DTI: {policy.max_dti_ratio:.0%}  |  "
        f"Max LTV: {policy.max_ltv_ratio:.1f}%  |  Min Tenure: {policy.min_employment_years} yrs"
    )
    pdf.cell(0, 7, text=gates_text, border=1, new_x="LMARGIN", new_y="NEXT")

    # Bottleneck Table
    pdf.ln(8)
    pdf.set_font("helvetica", "B", 10)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(140, 9, text="Primary Decline Reason (4C's Waterfall)", border=1, fill=True)
    pdf.cell(50, 9, text="Count", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("helvetica", size=9)
    for reason, count in counts.items():
        if reason != "Approved":
            pdf.cell(140, 8, text=str(reason), border=1)
            pdf.cell(50, 8, text=str(count), border=1, new_x="LMARGIN", new_y="NEXT")

    # Sign-off
    pdf.ln(22)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(95, 5, text="__________________________", align="L")
    pdf.cell(95, 5, text="__________________________", new_x="LMARGIN", new_y="NEXT", align="R")
    pdf.set_font("helvetica", "", 9)
    pdf.cell(95, 5, text="Tanakala AI Automated Engine", align="L")
    pdf.cell(95, 5, text="Authorized Senior Underwriter", new_x="LMARGIN", new_y="NEXT", align="R")

    return bytes(pdf.output())
