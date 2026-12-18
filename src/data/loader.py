import re
from pathlib import Path
from typing import IO, Optional, Union
import numpy as np
import pandas as pd

class PortfolioDataLoader:
    """Enterprise ingestion layer supporting GitHub Repo, CSV Upload, and Google Sheets (No-API & API)."""

    REPO_SAMPLE_PATH = Path("data/sample/credit_risk_sample.csv")

    @staticmethod
    def _clean(df: pd.DataFrame) -> pd.DataFrame:
        df.columns = df.columns.str.strip()
        return df

    @classmethod
    def from_github_repo(cls, github_raw_url: Optional[str] = None) -> pd.DataFrame:
        """1. Loads bundled sample CSV from the GitHub repo, optional raw URL, or synthetic fallback."""
        if cls.REPO_SAMPLE_PATH.exists():
            return cls._clean(pd.read_csv(cls.REPO_SAMPLE_PATH))
        if github_raw_url:
            return cls._clean(pd.read_csv(github_raw_url))
        return cls.generate_synthetic()

    @classmethod
    def from_csv_upload(cls, uploaded_file: Union[str, Path, IO]) -> pd.DataFrame:
        """2. Loads manual CSV upload from Streamlit UI."""
        return cls._clean(pd.read_csv(uploaded_file))

    @classmethod
    def from_google_sheet_public(cls, sheet_url: str) -> pd.DataFrame:
        """3. Loads a Google Sheet WITHOUT API keys by converting the URL to a CSV export endpoint."""
        match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", sheet_url)
        if not match:
            raise ValueError("Invalid Google Sheets URL. Ensure it contains '/spreadsheets/d/<ID>'.")

        sheet_id = match.group(1)
        gid_match = re.search(r"[#&?]gid=([0-9]+)", sheet_url)
        gid_param = f"&gid={gid_match.group(1)}" if gid_match else ""

        export_url = f"https://google.com{sheet_id}/export?format=csv{gid_param}"
        return cls._clean(pd.read_csv(export_url))

    @classmethod
    def from_google_sheet_api(
        cls,
        sheet_url: str,
        credentials_dict: dict,
        worksheet_name: Optional[str] = None,
    ) -> pd.DataFrame:
        """4. Loads a private Google Sheet WITH Google API (GCP Service Account)."""
        import gspread
        from google.oauth2.service_account import Credentials

        scopes = [
            "https://googleapis.com",
            "https://googleapis.com",
        ]
        creds = Credentials.from_service_account_info(credentials_dict, scopes=scopes)
        client = gspread.authorize(creds)

        spreadsheet = client.open_by_url(sheet_url)
        worksheet = spreadsheet.worksheet(worksheet_name) if worksheet_name else spreadsheet.sheet1
        records = worksheet.get_all_records()
        return cls._clean(pd.DataFrame(records))

    @classmethod
    def generate_synthetic(cls, n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
        """Fallback stress-test portfolio generator."""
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
