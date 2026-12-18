import numpy as np
import pandas as pd
from pathlib import Path
from typing import Optional, Union, IO

class PortfolioDataLoader:
    """Centralized data ingestion for Sandbox (Synthetic/CSV) and Production sources."""

    @staticmethod
    def from_csv(source: Union[str, Path, IO]) -> pd.DataFrame:
        df = pd.read_csv(source)
        df.columns = df.columns.str.strip()
        return df

    @staticmethod
    def generate_synthetic(n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
        rng = np.random.default_rng(seed)
        loan_amnt = rng.integers(10_000, 500_000, n_rows)
        # Generate realistic LTV distribution (60% to 95%) instead of a constant 80%
        ltv_ratio = rng.uniform(60.0, 95.0, n_rows).round(2)

        return pd.DataFrame({
            "loan_amnt": loan_amnt,
            "person_income": rng.integers(20_000, 150_000, n_rows),
            "person_emp_length": rng.integers(0, 15, n_rows),
            "loan_percent_income": rng.uniform(0.10, 0.60, n_rows).round(3),
            "cb_person_default_on_file": rng.choice(["N", "Y"], n_rows, p=[0.8, 0.2]),
            "cb_person_cred_hist_length": rng.integers(2, 25, n_rows),
            "LTV_Ratio": ltv_ratio,
        })

    @classmethod
    def load(cls, uploaded_file: Optional[IO] = None, default_path: str = "data/raw/credit_risk_dataset.csv") -> pd.DataFrame:
        if uploaded_file is not None:
            return cls.from_csv(uploaded_file)
        if Path(default_path).exists():
            return cls.from_csv(default_path)
        return cls.generate_synthetic()
