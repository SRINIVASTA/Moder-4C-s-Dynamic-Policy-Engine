from datetime import datetime, timezone
import json
import logging
import uuid
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO, format="%(message)s")
audit_logger = logging.getLogger("moder_mcp_audit")

mcp = FastMCP("Moder4CsUnderwritingMCP")


class UnderwritingMCPInput(BaseModel):
  loan_id: str = Field(..., pattern=r"^LN-\d{5,}$")
  fico: int = Field(..., ge=300, le=850)
  dti: float = Field(..., ge=0.0, le=100.0)
  ltv: float = Field(..., ge=0.0, le=150.0)
  loan_amount: float = Field(..., gt=0)
  prior_default: bool = False


@mcp.tool()
def evaluate_4cs_underwriting(
    loan_id: str,
    fico: int,
    dti: float,
    ltv: float,
    loan_amount: float,
    prior_default: bool = False,
) -> dict:
  """Evaluates a residential mortgage against FNMA-4C-2026.1 rules with ECOA codes and HITL gating."""
  trace_id = str(uuid.uuid4())
  req = UnderwritingMCPInput(
      loan_id=loan_id,
      fico=fico,
      dti=dti,
      ltv=ltv,
      loan_amount=loan_amount,
      prior_default=prior_default,
  )

  # Deterministic ECOA / Reg B Adverse Action Checks
  ecoa_codes = []
  if req.prior_default:
    ecoa_codes.append("R01_PRIOR_DEFAULT")
  if req.dti > 43.0:
    ecoa_codes.append("R02_HIGH_DTI")
  if req.fico < 620:
    ecoa_codes.append("R03_LOW_FICO")
  if req.ltv > 80.0:
    ecoa_codes.append("R04_HIGH_LTV")

  # Human-in-the-Loop (HITL) Escalation Gate for Jumbo / Borderline Loans
  if ecoa_codes:
    decision = "DECLINE"
    requires_hitl = False
  elif req.loan_amount > 766550 or (req.dti > 40.0 and req.fico < 660):
    decision = "ESCALATE_TO_SENIOR_UNDERWRITER"
    requires_hitl = True
  else:
    decision = "APPROVE"
    requires_hitl = False

  result = {
      "trace_id": trace_id,
      "policy_version": "FNMA-4C-2026.1",
      "loan_id": req.loan_id,
      "decision": decision,
      "requires_human_approval": requires_hitl,
      "ecoa_adverse_action_codes": ecoa_codes,
      "timestamp_utc": datetime.now(timezone.utc).isoformat(),
  }

  audit_logger.info(json.dumps({"event": "MCP_TOOL_EXECUTION", **result}))
  return result


if __name__ == "__main__":
  mcp.run(transport="stdio")
