import yaml
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from src.schemas import PolicyConfig
from src.engine import UnderwritingEngine
from src.data.loader import PortfolioDataLoader
from src.data.repository import AuditRepository
from src.ai_analyst import UnderwritingAICopilot
from src.reporting import generate_audit_pdf
from src.email_service import send_audit_report_email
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
# 2. SIDEBAR: DATA, POLICY & AI CONTROLS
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
# 3. DETERMINISTIC ENGINE & REPORT GENERATION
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

total_apps = len(df_evaluated)
app_count = int(counts.get("Approved", 0))
declined_count = total_apps - app_count
app_rate = round((app_count / total_apps) * 100, 1) if total_apps > 0 else 0.0

ai_active_for_run = copilot.is_enabled
try:
    memo = copilot.generate_executive_brief(df_evaluated, active_policy)
except Exception as e:
    ai_active_for_run = False
    memo = UnderwritingAICopilot(api_key=None).generate_executive_brief(
        df_evaluated, active_policy
    )
    st.warning(f"Gemini API fallback triggered ({e}). Using deterministic audit summary.")

csv_data = (
    df_evaluated[df_evaluated["Decision"] == "Approved"]
    .to_csv(index=False)
    .encode("utf-8")
)

pdf_bytes = generate_audit_pdf(
    df_evaluated,
    active_policy,
    executive_memo=memo,
    ai_enabled=ai_active_for_run,
)

# ==========================================
# 4. SIDEBAR: AUDIT EXPORTS & EMAIL DISPATCH
# ==========================================
st.sidebar.header("📤 4. Audit Governance & Exports")

if st.sidebar.button("💾 Commit Run to Audit DB", use_container_width=True):
    repo = AuditRepository()
    repo.log_simulation(
        active_policy.policy_id, active_policy.model_dump(), df_evaluated
    )
    st.sidebar.success("✅ Logged to Audit Database.")

st.sidebar.download_button(
    "📥 Export Approved_Batch.csv",
    data=csv_data,
    file_name="Approved_Batch.csv",
    mime="text/csv",
    use_container_width=True,
)

st.sidebar.download_button(
    "📄 Download Tanakala Audit PDF",
    data=pdf_bytes,
    file_name=f"Audit_Report_{active_policy.policy_id}.pdf",
    mime="application/pdf",
    use_container_width=True,
)

with st.sidebar.expander("✉️ Dispatch Audit PDF via Email"):
    recipient_input = st.text_input(
        "Recipient Email(s)",
        placeholder="underwriter@bank.com, audit@firm.com",
        help="Separate multiple email addresses with commas.",
    )
    if st.button("📤 Send Audit Report PDF", use_container_width=True):
        if not recipient_input.strip():
            st.warning("Enter at least one recipient email.")
        else:
            with st.spinner("Sending encrypted TLS email..."):
                ok, status_msg = send_audit_report_email(
                    recipient_email=recipient_input,
                    policy_id=active_policy.policy_id,
                    approval_rate=app_rate,
                    total_apps=total_apps,
                    pdf_bytes=pdf_bytes,
                    filename=f"Audit_Report_{active_policy.policy_id}.pdf",
                )
            if ok:
                st.success(f"✅ {status_msg}")
            else:
                st.error(f"⚠️ {status_msg}")

# ==========================================
# 5. DESKTOP WORKSPACE: KPI RIBBON & CHARTS
# ==========================================
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Applications", total_apps)
k2.metric("Approved Loans", app_count)
k3.metric("Declined Loans", declined_count)
k4.metric("Approval Rate", f"{app_rate}%")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Portfolio Decision Distribution")
    fig_pie = go.Figure(
        data=[
            go.Pie(
                labels=counts.index,
                values=counts.values,
                hole=0.45,
                marker=dict(
                    colors=["#10b981", "#ef4444", "#f59e0b", "#3b82f6", "#8b5cf6"]
                ),
            )
        ]
    )
    fig_pie.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=15, b=15, l=10, r=10),
        height=340,
        showlegend=True,
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col2:
    st.subheader("4C's Decline Bottleneck Analysis")
    decline_series = counts[counts.index != "Approved"]
    if not decline_series.empty:
        bottleneck_df = pd.DataFrame({
            "Reason": decline_series.index,
            "Count": decline_series.values,
            "Share (%)": [round((v / declined_count) * 100, 1) for v in decline_series.values],
        }).sort_values("Count", ascending=True)

        fig_bar = go.Figure(
            data=[
                go.Bar(
                    x=bottleneck_df["Count"],
                    y=bottleneck_df["Reason"],
                    orientation="h",
                    text=[f"{c} ({s}%)" for c, s in zip(bottleneck_df["Count"], bottleneck_df["Share (%)"])],
                    textposition="auto",
                    marker_color="#ef4444",
                )
            ]
        )
        fig_bar.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=15, b=15, l=10, r=10),
            height=340,
            xaxis_title="Declined Applications",
            yaxis_title="",
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.success("✅ Zero declines — 100% portfolio approval achieved under active gates.")

# ==========================================
# 6. EXECUTIVE RISK MEMO & AUDIT TRAIL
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

# ==========================================
# 7. AGENTIC MCP SERVER & FINOS CALM GOVERNANCE
# ==========================================
import json

st.divider()
with st.expander(
    "🛠️ Developer & Architecture Governance (MCP Server + FINOS CALM)",
    expanded=False,
):
  mcp_tab, calm_tab = st.tabs([
      "🔌 Live MCP Tool Sandbox (evaluate_4cs_underwriting)",
      "🏛️ FINOS CALM Architecture & Controls",
  ])

  with mcp_tab:
    st.caption(
        "Simulate an autonomous AI agent (Google ADK / LangGraph) invoking "
        "`src/mcp_server.py` with schema validation and Human-in-the-Loop (HITL) gating."
    )
    c1, c2, c3 = st.columns(3)
    mcp_loan_id = c1.text_input("Loan ID", value="LN-90001")
    mcp_fico = c2.number_input("FICO Score", 300, 850, 725)
    mcp_dti = c3.number_input(
        "DTI Ratio (Decimal)", 0.05, 0.95, 0.36, step=0.01
    )

    c4, c5, c6 = st.columns(3)
    mcp_ltv = c4.number_input("LTV Ratio (%)", 10.0, 120.0, 78.0, step=1.0)
    mcp_emp = c5.number_input("Employment Years", 0.0, 40.0, 4.0, step=0.5)
    mcp_amt = c6.number_input(
        "Loan Amount ($)",
        10000.0,
        2000000.0,
        850000.0,
        step=25000.0,
        help="Amounts > $766,550 trigger mandatory Human-in-the-Loop escalation.",
    )

    if st.button("▶️ Execute MCP Agent Tool Call", use_container_width=True):
      try:
        from src.mcp_server import evaluate_4cs_underwriting

        mcp_response = evaluate_4cs_underwriting(
            loan_id=mcp_loan_id,
            fico=int(mcp_fico),
            dti_ratio=float(mcp_dti),
            ltv_ratio=float(mcp_ltv),
            employment_years=float(mcp_emp),
            loan_amount=float(mcp_amt),
            annual_income=220000.0,
            prior_default=False,
        )
        if mcp_response.get("requires_human_approval"):
          st.warning(
              "⚠️ Human-in-the-Loop (HITL) Escalation Triggered — Routed to Senior Underwriter Queue"
          )
        elif mcp_response.get("decision") == "APPROVE":
          st.success("✅ MCP Tool Execution: Auto-Approved Within Policy")
        else:
          st.error("🛑 MCP Tool Execution: Declined with ECOA Reason Codes")

        st.json(mcp_response)
      except Exception as e:
        st.error(f"MCP Validation / Execution Error: {e}")

  with calm_tab:
    st.caption(
        "Machine-readable architecture-as-code loaded directly from `architecture/calm-model.json`."
    )
    try:
      with open("architecture/calm-model.json", "r") as calm_file:
        calm_data = json.load(calm_file)

      col_nodes, col_controls = st.columns(2)
      with col_nodes:
        st.markdown("**System Nodes**")
        for node in calm_data.get("nodes", []):
          st.markdown(f"- **{node['name']}** (`{node['node-type']}`)")

      with col_controls:
        st.markdown("**Active Compliance Controls**")
        for ctrl_id, ctrl_info in calm_data.get("controls", {}).items():
          st.markdown(f"- **{ctrl_id}:** {ctrl_info['description']}")

      with st.expander("View Raw FINOS CALM JSON Artifact"):
        st.json(calm_data)
    except Exception as e:
      st.info(f"FINOS CALM artifact preview unavailable: {e}")

# Render Branded Sticky Footer
render_brand_footer()
