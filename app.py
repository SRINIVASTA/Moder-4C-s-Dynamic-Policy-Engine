import yaml
import streamlit as st
import plotly.graph_objects as go
from src.schemas import PolicyConfig
from src.engine import UnderwritingEngine
from src.data.loader import PortfolioDataLoader
from src.data.repository import AuditRepository
from src.ai_analyst import UnderwritingAICopilot
from src.reporting import generate_audit_pdf

st.set_page_config(page_title="Tanakala AI | Enterprise 4C's Policy Engine", layout="wide")
st.title("🏦 Moder 4C's Dynamic Policy Engine & Simulator")
st.markdown("Enterprise Mortgage Underwriting & Regulatory Audit Platform (**Credit, Capacity, Collateral, Capital**).")

with open("config/us_agency_2026_v1.yaml", "r") as f:
    raw_cfg = yaml.safe_load(f)
default_thresholds = raw_cfg["thresholds"]
base_policy_id = raw_cfg["policy_metadata"]["policy_id"]

# 1. Sidebar: Data Source (GitHub Repo or CSV Upload)
st.sidebar.header("📁 1. Portfolio Data Source")
source_mode = st.sidebar.radio(
    "Select Data Source",
    ["GitHub Repo Sample (Default)", "Upload CSV File"],
)

if source_mode == "Upload CSV File":
    uploaded = st.sidebar.file_uploader("Upload Loan Portfolio (.csv)", type=["csv"])
    df_raw = PortfolioDataLoader.from_csv_upload(uploaded) if uploaded else PortfolioDataLoader.from_github_repo()
else:
    df_raw = PortfolioDataLoader.from_github_repo()

# 2. Sidebar: Underwriting Policy Gates
st.sidebar.header("⚙️ 2. Underwriting Policy Gates")
fico_val = st.sidebar.slider("Minimum FICO (Credit)", 550, 750, default_thresholds["min_fico_score"])
dti_val = st.sidebar.slider("Maximum DTI Cap (Capacity)", 0.10, 0.70, float(default_thresholds["max_dti_ratio"]), step=0.01)
ltv_val = st.sidebar.slider("Maximum LTV Cap (Collateral)", 50.0, 100.0, float(default_thresholds["max_ltv_ratio"]), step=0.5)
emp_val = st.sidebar.slider("Min Employment Years (Capital)", 0, 10, default_thresholds["min_employment_years"])

# 3. Sidebar: Optional Google Gemini API
st.sidebar.header("✨ 3. Google Gemini AI (Optional)")
secret_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
user_gemini_key = st.sidebar.text_input(
    "Gemini API Key (Optional)",
    value=secret_key,
    type="password",
    help="Works with or without an API key. Add a Gemini key for AI Risk Copilot insights.",
)
copilot = UnderwritingAICopilot(api_key=user_gemini_key)
if copilot.is_enabled:
    st.sidebar.success("🟢 Gemini AI Copilot Active")
else:
    st.sidebar.info("⚪ Running in Standard Deterministic Mode")

active_policy = PolicyConfig(
    policy_id=base_policy_id,
    allow_prior_default=default_thresholds["allow_prior_default"],
    min_fico_score=fico_val,
    max_dti_ratio=dti_val,
    max_ltv_ratio=ltv_val,
    min_employment_years=emp_val,
)

# Run Deterministic 4C's Engine
engine = UnderwritingEngine(active_policy)
df_evaluated = engine.evaluate_portfolio(df_raw)
counts = df_evaluated["Decision"].value_counts()

# Dashboard Layout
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

# Executive Risk Memo (Works With or Without Gemini API)
st.divider()
st.subheader("🧠 Executive Underwriting Risk Memo")
try:
    memo = copilot.generate_executive_brief(df_evaluated, active_policy)
    st.markdown(memo)
except Exception as e:
    st.warning(f"Gemini API unavailable ({e}). Showing deterministic summary instead.")
    st.markdown(UnderwritingAICopilot(api_key=None).generate_executive_brief(df_evaluated, active_policy))

st.subheader("📋 Loan-Level Audit Trail (ECOA Adverse Action Codes)")
st.dataframe(df_evaluated.head(20), use_container_width=True)
