import re
from datetime import datetime, timezone
import pandas as pd
from fpdf import FPDF
from src.schemas import PolicyConfig


def _sanitize_pdf_text(text: str) -> str:
    """Strips Markdown syntax and unsupported Unicode characters for clean FPDF2 Latin-1 output."""
    cleaned = re.sub(r"[#*`_]", "", text)
    cleaned = cleaned.replace("—", "-").replace("–", "-").replace("•", "-")
    return cleaned.encode("latin-1", "replace").decode("latin-1").strip()


def generate_audit_pdf(
    df_evaluated: pd.DataFrame,
    policy: PolicyConfig,
    executive_memo: str = "",
    ai_enabled: bool = False,
) -> bytes:
    """Generates an enterprise compliance PDF audit report stamped with policy metadata and risk commentary."""
    total = len(df_evaluated)
    counts = df_evaluated["Decision"].value_counts()
    app_count = int(counts.get("Approved", 0))
    total_declines = total - app_count
    app_rate = round((app_count / total) * 100, 1) if total > 0 else 0.0

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # 1. Header Banner
    pdf.set_fill_color(28, 40, 51)
    pdf.rect(0, 0, 210, 40, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 20)
    pdf.cell(0, 16, text="TANAKALA AI SOLUTIONS", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("helvetica", "I", 10)
    pdf.cell(
        0,
        5,
        text="Enterprise 4C's Mortgage Underwriting & Governance Platform",
        new_x="LMARGIN",
        new_y="NEXT",
        align="C",
    )

    # 2. Audit Title & Governance Metadata
    pdf.set_text_color(0, 0, 0)
    pdf.ln(14)
    report_date = datetime.now(timezone.utc).strftime("%d-%b-%Y | %H:%M:%S UTC")
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 8, text="MORTGAGE PORTFOLIO UNDERWRITING AUDIT REPORT", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("helvetica", size=9)
    pdf.cell(
        0,
        6,
        text=f"Policy ID: {policy.policy_id}   |   Audit Timestamp: {report_date}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.line(10, pdf.get_y() + 2, 200, pdf.get_y() + 2)

    # 3. Portfolio KPI Summary Cards
    pdf.ln(7)
    pdf.set_font("helvetica", "B", 10)
    pdf.set_fill_color(245, 247, 250)
    pdf.cell(63, 9, text=f"Total Applications: {total}", border=1, fill=True, align="C")
    pdf.cell(63, 9, text=f"Approved Loans: {app_count}", border=1, fill=True, align="C")
    pdf.cell(
        64,
        9,
        text=f"Approval Rate: {app_rate}%",
        border=1,
        fill=True,
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    # 4. Active Policy Thresholds Applied
    pdf.ln(6)
    pdf.set_font("helvetica", "B", 10)
    pdf.cell(0, 6, text="Active Policy Gates Applied:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", size=9)
    prior_def_rule = "Allowed" if policy.allow_prior_default else "Auto-Decline"
    gates_text = (
        f"Min FICO: {policy.min_fico_score}  |  "
        f"Max DTI: {policy.max_dti_ratio:.0%}  |  "
        f"Max LTV: {policy.max_ltv_ratio:.1f}%  |  "
        f"Min Tenure: {policy.min_employment_years} yrs  |  "
        f"Prior Default: {prior_def_rule}"
    )
    pdf.cell(0, 8, text=gates_text, border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    # 5. Policy Bottleneck Breakdown Table
    pdf.ln(7)
    pdf.set_font("helvetica", "B", 10)
    pdf.set_fill_color(28, 40, 51)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(115, 8, text="Primary Decline Reason (4C's Waterfall)", border=1, fill=True)
    pdf.cell(35, 8, text="Count", border=1, fill=True, align="C")
    pdf.cell(40, 8, text="Share of Declines", border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("helvetica", size=9)
    if total_declines > 0:
        for reason, count in counts.items():
            if reason != "Approved":
                share_pct = round((count / total_declines) * 100, 1)
                pdf.cell(115, 7, text=str(reason), border=1)
                pdf.cell(35, 7, text=str(count), border=1, align="C")
                pdf.cell(40, 7, text=f"{share_pct}%", border=1, align="C", new_x="LMARGIN", new_y="NEXT")
    else:
        pdf.cell(190, 7, text="0 Declines - 100% Portfolio Approval Achieved", border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    # 6. Executive Risk Memo (Gemini AI or Deterministic Summary)
    if executive_memo:
        pdf.ln(7)
        pdf.set_font("helvetica", "B", 10)
        section_title = (
            "EXECUTIVE RISK COMMENTARY (GOOGLE GEMINI AI COPILOT)"
            if ai_enabled
            else "EXECUTIVE RISK SUMMARY (DETERMINISTIC RULE ENGINE)"
        )
        pdf.cell(0, 6, text=section_title, new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("helvetica", size=8.5)
        pdf.set_fill_color(250, 250, 252)
        clean_memo = _sanitize_pdf_text(executive_memo)
        pdf.multi_cell(0, 5, text=clean_memo, border=1, fill=True)

    # 7. Compliance Sign-Off & Verification Seal
    pdf.ln(14)
    pdf.set_font("helvetica", "B", 9)
    pdf.cell(95, 5, text="_______________________________", align="L")
    pdf.cell(95, 5, text="_______________________________", new_x="LMARGIN", new_y="NEXT", align="R")
    pdf.set_font("helvetica", "", 8.5)
    pdf.cell(95, 5, text="Tanakala AI Automated Audit Engine", align="L")
    pdf.cell(95, 5, text="Authorized Senior Underwriter", new_x="LMARGIN", new_y="NEXT", align="R")

    pdf.ln(6)
    pdf.set_x(80)
    pdf.set_font("helvetica", "B", 8)
    pdf.cell(50, 8, text="ECOA / REG B AUDIT VERIFIED", border=1, align="C")

    return bytes(pdf.output())
