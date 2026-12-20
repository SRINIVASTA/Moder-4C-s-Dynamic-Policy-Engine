from datetime import datetime, timezone
import json
import logging
import uuid
import pandas as pd
from pydantic import BaseModel, Field
import yaml

try:
  from mcp.server.mcpserver import MCPServer

  mcp = MCPServer("Moder4CsUnderwritingMCP", version="2026.1.0")
except ImportError:
  from mcp.server.fastmcp import FastMCP

  mcp = FastMCP("Moder4CsUnderwritingMCP")

from src.data.repository import AuditRepository
from src.engine import UnderwritingEngine
from src.schemas import PolicyConfig

logging.basicConfig(level=logging.INFO, format="%(message)s")
audit_logger = logging.getLogger("moder_mcp_audit")


def _load_active_policy() -> PolicyConfig:
  """Loads the versioned Policy-as-Code rules directly from YAML."""
  with open("config/us_agency_2026_v1.yaml", "r") as f:
    raw_cfg = yaml.safe_load(f)
  thresholds = raw_cfg["thresholds"]
  return PolicyConfig(
      policy_id=raw_cfg["policy_metadata"]["policy_id"],
      allow_prior_default=bool(thresholds["allow_prior_default"]),
      min_fico_score=int(thresholds["min_fico_score"]),
      max_dti_ratio=float(thresholds["max_dti_ratio"]),
      max_ltv_ratio=float(thresholds["max_ltv_ratio"]),
      min_employment_years=int(thresholds["min_employment_years"]),
  )


class UnderwritingMCPInput(BaseModel):
  loan_id: str = Field(..., pattern=r"^LN-\d{5,}$")
  fico: int = Field(..., ge=300, le=850)
  dti_ratio: float = Field(
      ..., ge=0.0, le=1.0, description="Decimal DTI ratio, e.g. 0.38"
  )
  ltv_ratio: float = Field(
      ..., ge=0.0, le=150.0, description="Percentage LTV, e.g. 80.0"
  )
  employment_years: float = Field(..., ge=0.0, le=50.0)
  loan_amount: float = Field(..., gt=0)
  annual_income: float = Field(..., gt=0)
  prior_default: bool = False


@mcp.tool()
def evaluate_4cs_underwriting(
    loan_id: str,
    fico: int,
    dti_ratio: float,
    ltv_ratio: float,
    employment_years: float,
    loan_amount: float,
    annual_income: float,
    prior_default: bool = False,
) -> dict:
  """Evaluates a mortgage application using the deterministic 4C's engine,

  logs to the SQLAlchemy audit ledger, and enforces Human-in-the-Loop (HITL)
  gating.
  """
  trace_id = str(uuid.uuid4())
  req = UnderwritingMCPInput(
      loan_id=loan_id,
      fico=fico,
      dti_ratio=dti_ratio,
      ltv_ratio=ltv_ratio,
      employment_years=employment_years,
      loan_amount=loan_amount,
      annual_income=annual_income,
      prior_default=prior_default,
  )

  policy = _load_active_policy()
  engine = UnderwritingEngine(policy)

  # Map validated MCP input to the DataFrame expected by UnderwritingEngine
  df_single = pd.DataFrame([{
      "loan_amnt": req.loan_amount,
      "person_income": req.annual_income,
      "person_emp_length": req.employment_years,
      "loan_percent_income": req.dti_ratio,
      "cb_person_default_on_file": "Y" if req.prior_default else "N",
      "FICO_Score": req.fico,
      "LTV_Ratio": req.ltv_ratio,
  }])

  df_eval = engine.evaluate_portfolio(df_single)
  row = df_eval.iloc[0]

  raw_decision = str(row["Decision"])
  ecoa_str = str(row["Adverse_Action_Codes"])
  ecoa_codes = [] if ecoa_str == "NONE" else ecoa_str.split(", ")

  # Human-in-the-Loop (HITL) Escalation Gate for Conforming Loan Limits or Borderline Risk
  if raw_decision != "Approved":
    final_decision = "DECLINE"
    requires_hitl = False
  elif req.loan_amount > 766550 or (
      req.dti_ratio > (policy.max_dti_ratio - 0.03)
      and req.fico < (policy.min_fico_score + 30)
  ):
    final_decision = "ESCALATE_TO_SENIOR_UNDERWRITER"
    requires_hitl = True
  else:
    final_decision = "APPROVE"
    requires_hitl = False

  # Persist decision to the shared SQLAlchemy Compliance Ledger
  repo = AuditRepository()
  repo.log_simulation(policy.policy_id, policy.model_dump(), df_eval)

  result = {
      "trace_id": trace_id,
      "policy_version": policy.policy_id,
      "loan_id": req.loan_id,
      "decision": final_decision,
      "requires_human_approval": requires_hitl,
      "ecoa_adverse_action_codes": ecoa_codes,
      "timestamp_utc": datetime.now(timezone.utc).isoformat(),
  }

  audit_logger.info(json.dumps({"event": "MCP_TOOL_EXECUTION", **result}))
  return result


@mcp.tool()
def get_recent_audit_runs(limit: int = 5) -> list[dict]:
  """Read-only MCP tool for AI agents to inspect recent compliance audit ledger entries."""
  safe_limit = max(1, min(limit, 25))
  repo = AuditRepository()
  df_audits = repo.get_recent_audits(limit=safe_limit)
  return df_audits.to_dict(orient="records")


if __name__ == "__main__":
  mcp.run(transport="stdio")
