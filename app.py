import yaml
import streamlit as st
import plotly.graph_objects as go
from src.schemas import PolicyConfig
from src.engine import UnderwritingEngine
from src.data.loader import PortfolioDataLoader
from src.data.repository import AuditRepository
from src.reporting import generate_audit_pdf

st.set_page_config(page_title="Tanakala AI | Enterprise 4C's Policy Engine", layout="wide")
st.title("🏦 Moder 4C's Dynamic Policy Engine & Simulator")
st.markdown("Enterprise Mortgage Underwriting & Regulatory Audit Platform (**Credit, Capacity, Collateral, Capital**).")

# Load baseline policy from YAML
with open("config/us_agency_2026_v1.yaml", "r") as f:
    raw_cfg = yaml.safe_load(f)
default_thresholds = raw_cfg["thresholds"]
base_policy_id = raw_cfg["policy_metadata"]["policy_id"]

# 1. Sidebar: Multi-Source Data Ingestion
st.sidebar.header("📁 1. Portfolio Data Source")
source_mode = st.sidebar.radio(
    "Data Source",
    [
        "GitHub Repo Sample (Default)",
        "Upload CSV File",
        "Google Sheets (No API - Public Link)",
        "Google Sheets API (Service Account)",
    ],
)

try:
    if source_mode == "GitHub Repo Sample (Default)":
        df_raw = PortfolioDataLoader.from_github_repo()
    elif source_mode == "Upload CSV File":
        uploaded = st.sidebar.file_uploader("Upload Loan Portfolio (.csv)", type=["csv"])
        df_raw = PortfolioDataLoader.from_csv_upload(uploaded) if uploaded else PortfolioDataLoader.from_github_repo()
    elif source_mode == "Google Sheets (No API - Public Link)":
        url = st.sidebar.text_input("Public Google Sheet URL")
        df_raw = PortfolioDataLoader.from_google_sheet_public(url) if url else PortfolioDataLoader.from_github_repo()
    else:
        url = st.sidebar.text_input("Private Google Sheet URL")
        ws = st.sidebar.text_input("Worksheet Name (Optional)")
        if url and "gcp_service_account" in st.secrets:
            df_raw = PortfolioDataLoader.from_google_sheet_api(url, dict(st.secrets["gcp_service_account"]), ws or None)
        else:
            st.sidebar.info("Configure `[gcp_service_account]` in Secrets & enter URL.")
            df_raw = PortfolioDataLoader.from_github_repo()
except Exception as e:
    st.sidebar.error(f"Ingestion Error: {e}")
    df_raw = PortfolioDataLoader.from_github_repo()

# 2. Sidebar: Dynamic Policy Sandbox
st.sidebar.header("⚙️ 2. Underwriting Policy Gates")
fico_val = st.sidebar.slider("Minimum FICO (Credit)", 550, 750, default_thresholds["min_fico_score"])
dti_val = st.sidebar.slider("Maximum DTI Cap (Capacity)", 0.10, 0.70, float(default_thresholds["max_dti_ratio"]), step=0.01)
ltv_val = st.sidebar.slider("Maximum LTV Cap (Collateral)", 50.0, 100.0, float(default_thresholds["max_ltv_ratio"]), step=0.5)
emp_val = st.sidebar.slider("Min Employment Years (Capital)", 0, 10, default_thresholds["min_employment_years"])

active_policy = PolicyConfig(
    policy_id=base_policy_id,
    allow_prior_default=default_thresholds["allow_prior_default"],
    min_fico_score=fico_val,
    max_dti_ratio=dti_val,
    max_ltv_ratio=ltv_val,
    min_employment_years=emp_val,
)

# 3. Run Vectorized Engine
engine = UnderwritingEngine(active_policy)
df_evaluated = engine.evaluate_portfolio(df_raw)
counts = df_evaluated["Decision"].value_counts()

# 4. Dashboard & Exports
col1, col2 = st.columns(2)
with col1:
    st.subheader("Approval vs. Decline Breakdown")
    fig = go.Figure(data=[go.Pie(labels=counts.index, values=counts.values, hole=0.4)])
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Portfolio Metrics & Audit Exports")
    app_count = int(counts.get("Approved", 0))
    app_rate = round((app_count / len(df_evaluated) * 100), 1)

    m1, m2, m3 = st.columns(3)
    m1.metric("Applications", len(df_evaluated))
    m2.metric("Approved", app_count)
    m3.metric("Approval Rate", f"{app_rate}%")

    if st.button("💾 Commit Run to Audit Database", use_container_width=True):
        repo = AuditRepository()
        repo.log_simulation(active_policy.policy_id, active_policy.model_dump(), df_evaluated)
        st.success("Simulation run logged to Audit Database.")

    csv_data = df_evaluated[df_evaluated["Decision"] == "Approved"].to_csv(index=False).encode("utf-8")
    st.download_button("📥 Export Approved_Batch.csv", data=csv_data, file_name="Approved_Batch.csv", use_container_width=True)

    pdf_bytes = generate_audit_pdf(df_evaluated, active_policy)
    st.download_button("📄 Download Tanakala Audit PDF", data=pdf_bytes, file_name="Audit_Report.pdf", mime="application/pdf", use_container_width=True)

st.subheader("📋 Loan-Level Audit Trail (ECOA Adverse Action Codes)")
st.dataframe(df_evaluated.head(20), use_container_width=True)
