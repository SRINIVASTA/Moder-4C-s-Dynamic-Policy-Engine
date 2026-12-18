from pydantic import BaseModel, Field, field_validator
from typing import Optional

class PolicyConfig(BaseModel):
    policy_id: str = "CUSTOM-SANDBOX"
    allow_prior_default: bool = False
    min_fico_score: int = Field(620, ge=300, le=850)
    max_dti_ratio: float = Field(0.43, gt=0.0, le=1.0)
    max_ltv_ratio: float = Field(80.0, gt=0.0, le=100.0)
    min_employment_years: int = Field(2, ge=0, le=50)

class LoanApplication(BaseModel):
    loan_amnt: float = Field(..., gt=0)
    person_income: float = Field(..., gt=0)
    person_emp_length: float = Field(..., ge=0)
    loan_percent_income: float = Field(..., ge=0, le=1.0)
    cb_person_default_on_file: str = Field(..., pattern="^(Y|N)$")
    FICO_Score: int = Field(..., ge=300, le=850)
    LTV_Ratio: Optional[float] = Field(80.0, gt=0, le=100.0)
