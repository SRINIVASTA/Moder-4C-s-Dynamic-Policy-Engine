"""
SMTP Pipeline supporting multi-part payloads for automated 4C's Underwriting Audit Report distribution.
Reads credentials from `st.secrets` (`[gmail]`, `[smtp]`, or `[header]`) and sends via Gmail SMTP TLS.
"""

from __future__ import annotations

from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
from typing import Tuple

import streamlit as st


class UnderwritingAuditEmailService:
    """SMTP Pipeline supporting multi-part payloads for automated 4C's Underwriting Audit PDF distribution."""

    @staticmethod
    def send_pdf_bytes(
        recipient_string: str,
        pdf_bytes: bytes,
        filename: str,
        sender_email: str,
        app_password: str,
        subject: str | None = None,
        body: str | None = None,
    ) -> int:
        if not pdf_bytes:
            raise ValueError("PDF payload is empty.")

        recipient_list = [
            email.strip()
            for email in recipient_string.split(",")
            if email.strip()
        ]
        if not recipient_list:
            raise ValueError("No valid recipient email addresses found.")

        email_subject = (
            subject
            or "Mortgage Portfolio 4C's Underwriting Audit Report"
        )
        email_body = (
            body
            or (
                "Hello,\n\n"
                "Please find attached the automated 4C's Mortgage Underwriting Audit Report "
                "(Credit, Capacity, Collateral, Capital) including ECOA Adverse Action breakdown "
                "and executive risk commentary.\n\n"
                "Regards,\n"
                "Tanakala AI Solutions | Underwriting Governance"
            )
        )

        clean_sender = sender_email.strip()
        clean_pwd = app_password.strip().replace(" ", "")

        msg = MIMEMultipart()
        msg["From"] = clean_sender
        msg["To"] = ", ".join(recipient_list)
        msg["Subject"] = email_subject

        msg.attach(MIMEText(email_body, "plain"))

        part = MIMEApplication(pdf_bytes, Name=filename)
        part["Content-Disposition"] = f'attachment; filename="{filename}"'
        msg.attach(part)

        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=20)
        try:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(clean_sender, clean_pwd)
            server.sendmail(clean_sender, recipient_list, msg.as_string())
        finally:
            server.quit()

        return len(recipient_list)


def send_audit_report_email(
    recipient_email: str,
    policy_id: str,
    approval_rate: float,
    total_apps: int,
    pdf_bytes: bytes,
    filename: str | None = None,
) -> Tuple[bool, str]:
    """Helper wrapper called by `app.py` using credentials stored in `st.secrets`."""
    try:
        gmail_cfg = st.secrets.get("gmail", {}) if hasattr(st, "secrets") else {}
        smtp_cfg = st.secrets.get("smtp", {}) if hasattr(st, "secrets") else {}
        header_cfg = st.secrets.get("header", {}) if hasattr(st, "secrets") else {}

        sender_email = (
            gmail_cfg.get("username")
            or gmail_cfg.get("sender_email")
            or smtp_cfg.get("sender_email")
            or smtp_cfg.get("username")
            or header_cfg.get("username", "")
        )
        app_password = (
            gmail_cfg.get("app_password")
            or gmail_cfg.get("password")
            or smtp_cfg.get("app_password")
            or smtp_cfg.get("password")
            or header_cfg.get("app_password", "")
        )

        if not sender_email or not app_password:
            return (
                False,
                "Missing `[gmail]` (`username`, `app_password`) or `[smtp]` in `.streamlit/secrets.toml`.",
            )

        safe_filename = filename or f"Audit_Report_{policy_id}.pdf"
        company_name = header_cfg.get("company_name", "Tanakala AI Solutions")
        founder_name = header_cfg.get("founder_name", "Appala Srinivas Tanakala")

        subject = f"4C's Underwriting Audit Report ({policy_id}) | {company_name}"
        body = (
            f"Dear Risk Committee / Underwriting Lead,\n\n"
            f"Please find attached the automated 4C's Mortgage Underwriting Audit Report "
            f"evaluated under Policy ID {policy_id}.\n\n"
            f"Batch Summary:\n"
            f"- Total Applications Evaluated: {total_apps}\n"
            f"- Portfolio Approval Rate: {approval_rate}%\n"
            f"- Compliance Standard: ECOA / Regulation B Adverse Action Tracking\n\n"
            f"Best regards,\n"
            f"{founder_name}\n"
            f"{company_name}"
        )

        sent_count = UnderwritingAuditEmailService.send_pdf_bytes(
            recipient_string=recipient_email,
            pdf_bytes=pdf_bytes,
            filename=safe_filename,
            sender_email=sender_email,
            app_password=app_password,
            subject=subject,
            body=body,
        )
        return True, f"Audit Report PDF successfully emailed to {sent_count} recipient(s)!"
    except Exception as exc:
        return False, f"Email delivery failed: {exc}"
