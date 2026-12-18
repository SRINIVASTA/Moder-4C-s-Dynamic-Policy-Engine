import pandas as pd
from src.schemas import PolicyConfig
from src.engine import UnderwritingEngine

def test_fico_boundary_conditions():
    policy = PolicyConfig(min_fico_score=620)
    engine = UnderwritingEngine(policy)

    df = pd.DataFrame([
        # Exact boundary: 620 should pass
        {"loan_amnt": 200000, "person_income": 80000, "person_emp_length": 3,
         "loan_percent_income": 0.30, "cb_person_default_on_file": "N", "FICO_Score": 620, "LTV_Ratio": 75.0},
        # 1 point below boundary: 619 should fail
        {"loan_amnt": 200000, "person_income": 80000, "person_emp_length": 3,
         "loan_percent_income": 0.30, "cb_person_default_on_file": "N", "FICO_Score": 619, "LTV_Ratio": 75.0},
    ])

    evaluated = engine.evaluate_portfolio(df)
    assert evaluated.loc[0, "Decision"] == "Approved"
    assert evaluated.loc[1, "Decision"] == "Declined (Credit - Low FICO)"
    assert evaluated.loc[1, "Adverse_Action_Codes"] == "R03_LOW_FICO"
