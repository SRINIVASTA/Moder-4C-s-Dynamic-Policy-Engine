import numpy as np
import pandas as pd
from src.schemas import PolicyConfig

class UnderwritingEngine:
    def __init__(self, policy: PolicyConfig):
        self.policy = policy

    def evaluate_portfolio(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        result.columns = result.columns.str.strip()

        # Feature engineering fallback if columns are missing
        if "FICO_Score" not in result.columns:
            result["FICO_Score"] = (580 + (result["cb_person_cred_hist_length"] * 8)).clip(300, 850)
        if "LTV_Ratio" not in result.columns:
            result["LTV_Ratio"] = 80.0

        # Vectorized boolean failure masks (4C's + Character)
        fail_character = (
            (result["cb_person_default_on_file"] == "Y")
            if not self.policy.allow_prior_default
            else pd.Series(False, index=result.index)
        )
        fail_capacity = result["loan_percent_income"] > self.policy.max_dti_ratio
        fail_credit = result["FICO_Score"] < self.policy.min_fico_score
        fail_collateral = result["LTV_Ratio"] > self.policy.max_ltv_ratio
        fail_capital = result["person_emp_length"] < self.policy.min_employment_years

        # Primary Waterfall Decision (Fast vectorized np.select)
        conditions = [fail_character, fail_capacity, fail_credit, fail_collateral, fail_capital]
        choices = [
            "Declined (Character - Prior Default)",
            "Declined (Capacity - High DTI)",
            "Declined (Credit - Low FICO)",
            "Declined (Collateral - High LTV)",
            "Declined (Capital - Short Work History)",
        ]
        result["Decision"] = np.select(conditions, choices, default="Approved")

        # Capture ALL triggered adverse action codes (Regulatory Compliance)
        reason_map = {
            "R01_PRIOR_DEFAULT": fail_character,
            "R02_HIGH_DTI": fail_capacity,
            "R03_LOW_FICO": fail_credit,
            "R04_HIGH_LTV": fail_collateral,
            "R05_SHORT_TENURE": fail_capital,
        }
        reasons = pd.DataFrame(reason_map)
        result["Adverse_Action_Codes"] = reasons.apply(
            lambda r: ", ".join(r.index[r]) if r.any() else "NONE", axis=1
        )
        result["Policy_Version"] = self.policy.policy_id
        return result
