import streamlit as st
from src.data.loader import PortfolioDataLoader

st.sidebar.header("📁 Enterprise Data Source")
source_mode = st.sidebar.radio(
    "Select Portfolio Source",
    [
        "GitHub Repo Sample (Default)",
        "Upload CSV File",
        "Google Sheets (No API - Public Link)",
        "Google Sheets API (Private / Service Account)",
    ],
)

try:
    if source_mode == "GitHub Repo Sample (Default)":
        df_base = PortfolioDataLoader.from_github_repo()
        st.sidebar.caption("✅ Loaded bundled GitHub repository dataset.")

    elif source_mode == "Upload CSV File":
        uploaded_file = st.sidebar.file_uploader("Upload Loan Portfolio (.csv)", type=["csv"])
        df_base = (
            PortfolioDataLoader.from_csv_upload(uploaded_file)
            if uploaded_file
            else PortfolioDataLoader.from_github_repo()
        )

    elif source_mode == "Google Sheets (No API - Public Link)":
        gsheet_url = st.sidebar.text_input(
            "Paste Public Google Sheet URL",
            placeholder="https://google.com...",
        )
        if gsheet_url:
            df_base = PortfolioDataLoader.from_google_sheet_public(gsheet_url)
            st.sidebar.success("✅ Connected via Public CSV Stream")
        else:
            df_base = PortfolioDataLoader.from_github_repo()

    elif source_mode == "Google Sheets API (Private / Service Account)":
        gsheet_url = st.sidebar.text_input("Private Google Sheet URL")
        ws_name = st.sidebar.text_input("Worksheet Name (Optional)", placeholder="Sheet1")
        if gsheet_url and "gcp_service_account" in st.secrets:
            df_base = PortfolioDataLoader.from_google_sheet_api(
                gsheet_url,
                dict(st.secrets["gcp_service_account"]),
                ws_name or None,
            )
            st.sidebar.success("✅ Authenticated via Google Sheets API")
        else:
            st.sidebar.info("Add `[gcp_service_account]` to Streamlit Secrets & enter URL.")
            df_base = PortfolioDataLoader.from_github_repo()

except Exception as e:
    st.sidebar.error(f"Data Ingestion Error: {e}")
    df_base = PortfolioDataLoader.from_github_repo()
