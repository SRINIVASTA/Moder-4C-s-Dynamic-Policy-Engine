from pathlib import Path
from typing import IO, Optional, Union
import numpy as np
import pandas as pd

class PortfolioDataLoader:
    """Clean ingestion layer for GitHub Repository data and manual CSV uploads."""

    REPO_SAMPLE_PATH = Path("data/sample/credit_risk_sample.csv")

    @staticmethod
    def _clean(df: pd.DataFrame) -> pd.DataFrame:
        df.columns = df.columns.str.strip()
        return df

    @classmethod
    def from_github_repo(cls, github_raw_url: Optional[str] = None) -> pd.DataFrame:
        if cls.REPO_SAMPLE_PATH.exists():
            return cls._clean(pd.read_csv(cls.REPO_SAMPLE_PATH))
        if github_raw_url:
            return cls._clean(pd.read_csv(github_raw_url))
        return cls.generate_synthetic()

    @classmethod
    def from_csv_upload(cls, uploaded_file: Union[str, Path, IO]) -> pd.DataFrame:
        return cls._clean(pd.read_csv(uploaded_file))

    @classmethod
    def generate_synthetic(cls, n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
        rng = np.random.default_rng(seed)
        return pd.DataFrame({
            "loan_amnt": rng.integers(10_000, 500_000, n_rows),
            "person_income": rng.integers(20_000, 150_000, n_rows),
            "person_emp_length": rng.integers(0, 15, n_rows),
            "loan_percent_income": rng.uniform(0.10, 0.60, n_rows).round(3),
            "cb_person_default_on_file": rng.choice(["N", "Y"], n_rows, p=[0.8, 0.2]),
            "cb_person_cred_hist_length": rng.integers(2, 25, n_rows),
            "LTV_Ratio": rng.uniform(60.0, 95.0, n_rows).round(2),
        })
