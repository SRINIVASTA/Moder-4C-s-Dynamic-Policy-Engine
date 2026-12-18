import yaml
import streamlit as st
import plotly.graph_objects as go
from src.schemas import PolicyConfig
from src.engine import UnderwritingEngine
from src.data.loader import PortfolioDataLoader
from src.data.repository import AuditRepository
from src.ai_analyst import UnderwritingAICopilot
from src.reporting import generate_audit_pdf
from src.ui_theme import inject_app_css, render_brand_footer

# ==========================================
# 1. PAGE CONFIGURATION & THEME INJECTION
# ==========================================
st.set_page_config(
    page_title="Tanakala AI | Enterprise 4C's Policy Engine",
    page_icon="🏦",
    layout="wide",
)
inject_app_css()

st.title("🏦 Moder 4C's Dynamic Policy Engine & Simulator")
st.markdown(
    "Enterprise Mortgage Underwriting & Regulatory Audit Platform "
    "(**Credit, Capacity, Collateral, Capital**)."
)

# Load baseline policy rules from YAML (Policy-as-Code)
with open("config/us_agency_2026_v1.yaml", "r") as f:
    raw_cfg = yaml.safe_load(f)
default_thresholds = raw_cfg["thresholds"]
base_policy_id = raw_cfg["policy_metadata"]["policy_id"]

# ==========================================
# 2. SIDEBAR: PORTFOLIO DATA INGESTION
# ==========================================
st.sidebar.header("📁 1. Portfolio Data Source")
source_mode = st.sidebar.radio(
    "Select Data Source",
    ["GitHub Repo Sample (Default)", "Upload CSV File"],
)

try:
    if source_mode == "Upload CSV File":
        uploaded = st.sidebar.file_uploader("Upload Loan Portfolio (.csv)", type=["csv"])
        if uploaded is not None:
            df_raw = PortfolioDataLoader.from_csv_upload(uploaded)
            st.sidebar.caption(f"✅ Loaded uploaded file: `{uploaded.name}`")
        else:
            df_raw = PortfolioDataLoader.from_github_repo()
            st.sidebar.caption("ℹ️ Awaiting CSV upload — showing GitHub sample dataset.")
    else:
        df_raw = PortfolioDataLoader.from_github_repo()
        st.sidebar.caption("✅ Loaded bundled GitHub repository dataset.")
except Exception as e:
    st.sidebar.error(f"Data Load Error: {e}")
    df_raw = PortfolioDataLoader.generate_synthetic(n_rows=200)

# ==========================================
# 3. SIDEBAR: UNDERWRITING POLICY GATES
# ==========================================
st.sidebar.header("⚙️ 2. Underwriting Policy Gates")
fico_val = st.sidebar.slider(
    "Minimum FICO (Credit)", 550, 750, int(default_thresholds["min_fico_score"])
)
dti_val = st.sidebar.slider(
    "Maximum DTI Cap (Capacity)",
    0.10,
    0.70,
    float(default_thresholds["max_dti_ratio"]),
    step=0.01,
)
ltv_val = st.sidebar.slider(
    "Maximum LTV Cap (Collateral)",
    50.0,
    100.0,
    float(default_thresholds["max_ltv_ratio"]),
    step=0.5,
)
emp_val = st.sidebar.slider(
    "Min Employment Years (Capital)",
    0,
    10,
    int(default_thresholds["min_employment_years"]),
)

# ==========================================
# 4. SIDEBAR: OPTIONAL GOOGLE GEMINI AI
# ==========================================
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

# ==========================================
# 5. DETERMINISTIC 4C'S ENGINE EXECUTION
# ==========================================
active_policy = PolicyConfig(
    policy_id=base_policy_id,
    allow_prior_default=bool(default_thresholds["allow_prior_default"]),
    min_fico_score=fico_val,
    max_dti_ratio=dti_val,
    max_ltv_ratio=ltv_val,
    min_employment_years=emp_val,
)

engine = UnderwritingEngine(active_policy)
df_evaluated = engine.evaluate_portfolio(df_raw)
counts = df_evaluated["Decision"].value_counts()

# Generate Executive Risk Memo (Gemini AI or Deterministic Fallback)
ai_active_for_run = copilot.is_enabled
try:
    memo = copilot.generate_executive_brief(df_evaluated, active_policy)
except Exception as e:
    ai_active_for_run = False
    memo = UnderwritingAICopilot(api_key=None).generate_executive_brief(
        df_evaluated, active_policy
    )
    st.warning(f"Gemini API fallback triggered ({e}). Using deterministic audit summary.")

# ==========================================
# 6. DASHBOARD ANALYTICS & AUDIT EXPORTS
# ==========================================
col1, col2 = st.columns(2)

with col1:
    st.subheader("Approval vs. Decline Breakdown")
    fig = go.Figure(
        data=[
            go.Pie(
                labels=counts.index,
                values=counts.values,
                hole=0.4,
                marker=dict(
                    colors=["#10b981", "#ef4444", "#f59e0b", "#3b82f6", "#8b5cf6"]
                ),
            )
        ]
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=10, b=10, l=10, r=10),
        showlegend=True,
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Portfolio Metrics & Audit Exports")
    app_count = int(counts.get("Approved", 0))
    total_apps = len(df_evaluated)
    app_rate = round((app_count / total_apps) * 100, 1) if total_apps > 0 else 0.0

    m1, m2, m3 = st.columns(3)
    m1.metric("Applications", total_apps)
    m2.metric("Approved", app_count)
    m3.metric("Approval Rate", f"{app_rate}%")

    st.divider()

    # Commit Run to Immutable Audit Database
    if st.button("💾 Commit Run to Audit Database", use_container_width=True):
        repo = AuditRepository()
        repo.log_simulation(
            active_policy.policy_id, active_policy.model_dump(), df_evaluated
        )
        st.success("✅ Simulation run permanently logged to Audit Database.")

    # Export Approved Batch CSV
    csv_data = (
        df_evaluated[df_evaluated["Decision"] == "Approved"]
        .to_csv(index=False)
        .encode("utf-8")
    )
    st.download_button(
        "📥 Export Approved_Batch.csv",
        data=csv_data,
        file_name="Approved_Batch.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # Export Tanakala AI Compliance PDF (Includes Risk Memo)
    pdf_bytes = generate_audit_pdf(
        df_evaluated,
        active_policy,
        executive_memo=memo,
        ai_enabled=ai_active_for_run,
    )
    st.download_button(
        "📄 Download Tanakala Audit PDF",
        data=pdf_bytes,
        file_name="Audit_Report.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

# ==========================================
# 7. EXECUTIVE RISK MEMO & AUDIT TRAIL
# ==========================================
st.divider()
st.subheader("🧠 Executive Underwriting Risk Memo")
st.markdown(memo)

st.divider()
st.subheader("📋 Loan-Level Audit Trail (ECOA Adverse Action Codes)")


def _highlight_decision(val: str) -> str:
    if val == "Approved":
        return "background-color: rgba(16, 185, 129, 0.22); color: #6ee7b7; font-weight: 600;"
    return "background-color: rgba(239, 68, 68, 0.22); color: #fca5a5; font-weight: 600;"


st.dataframe(
    df_evaluated.style.map(_highlight_decision, subset=["Decision"]),
    use_container_width=True,
)

# Render Branded Sticky Footer
render_brand_footer()
