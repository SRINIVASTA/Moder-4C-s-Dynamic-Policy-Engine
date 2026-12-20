from pydantic import ValidationError
import pytest
from src.mcp_server import evaluate_4cs_underwriting, get_recent_audit_runs


def test_mcp_auto_approve_conforming_loan():
    result = evaluate_4cs_underwriting(
        loan_id="LN-10001",
        fico=740,
        dti_ratio=0.32,
        ltv_ratio=75.0,
        employment_years=5.0,
        loan_amount=350000.0,
        annual_income=120000.0,
        prior_default=False,
    )
    assert result["decision"] == "APPROVE"
    assert result["requires_human_approval"] is False
    assert result["ecoa_adverse_action_codes"] == []
    assert result["policy_version"] == "FNMA-4C-2026.1"


def test_mcp_ecoa_decline_and_reason_codes():
    result = evaluate_4cs_underwriting(
        loan_id="LN-10002",
        fico=590,
        dti_ratio=0.48,
        ltv_ratio=75.0,
        employment_years=3.0,
        loan_amount=250000.0,
        annual_income=90000.0,
        prior_default=False,
    )
    assert result["decision"] == "DECLINE"
    assert "R03_LOW_FICO" in result["ecoa_adverse_action_codes"]
    assert "R02_HIGH_DTI" in result["ecoa_adverse_action_codes"]


def test_mcp_hitl_escalation_for_jumbo_loan():
    result = evaluate_4cs_underwriting(
        loan_id="LN-10003",
        fico=760,
        dti_ratio=0.30,
        ltv_ratio=70.0,
        employment_years=6.0,
        loan_amount=950000.0,
        annual_income=300000.0,
        prior_default=False,
    )
    assert result["decision"] == "ESCALATE_TO_SENIOR_UNDERWRITER"
    assert result["requires_human_approval"] is True


def test_mcp_rejects_malformed_loan_id():
    with pytest.raises(ValidationError):
        evaluate_4cs_underwriting(
            loan_id="DROP TABLE loans;--",
            fico=720,
            dti_ratio=0.30,
            ltv_ratio=75.0,
            employment_years=4.0,
            loan_amount=200000.0,
            annual_income=90000.0,
        )


def test_mcp_audit_ledger_read_tool():
    audits = get_recent_audit_runs(limit=3)
    assert isinstance(audits, list)
    assert len(audits) >= 1
