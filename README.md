# 🏦 Moder 4C's Dynamic Policy Engine & Simulator

An enterprise mortgage underwriting and regulatory audit platform (`Credit`, `Capacity`, `Collateral`, `Capital`) built with **Policy-as-Code**, vectorized NumPy logic gates, a **Model Context Protocol (MCP SDK v2) Server**, **FINOS CALM 1.0** architecture governance, immutable SQLAlchemy audit logging, automated **Tanakala AI** PDF compliance reporting, and an optional **Google Gemini AI Risk Copilot**.

## About

**Moder 4C's Dynamic Policy Engine & Simulator** eliminates manual underwriting bottlenecks and spreadsheet drift by decoupling US residential mortgage policy rules from application logic. Every loan batch is deterministically evaluated against versioned agency thresholds (`FNMA-4C-2026.1`), capturing **all** triggered **ECOA / Regulation B Adverse Action Codes** (`R01`–`R05`) alongside pre-calculated bottleneck analytics, Human-in-the-Loop (HITL) escalation gates, and encrypted SMTP TLS report dispatch.

Built and maintained by [@SRINIVASTA](https://github.com/SRINIVASTA), this repository hosts a dark-themed Streamlit command center, a Pydantic-validated Policy-as-Code configuration layer, a high-speed vectorized 4C's evaluation engine, a schema-enforced **MCP SDK v2 tool server** for autonomous agents, a **FINOS CALM 1.0** architecture-as-code specification, an environment-aware SQLite/PostgreSQL audit ledger, and a zero-hallucination Gemini 2.5 Flash risk analyst with deterministic fallback.

<img src="assets/desktop.png" alt="Moder 4C's Dynamic Policy Engine Dashboard">

📄 **[View Sample ECOA / Reg B Underwriting Audit PDF](assets/sample_audit_report.pdf)**

## Modules in this repo

| Module | Description |
| :--- | :--- |
| `src/schemas.py` | Pydantic data contracts (`PolicyConfig`, `LoanApplication`) enforcing strict numeric bounds (`FICO`, `DTI`, `LTV`, `Tenure`) before underwriting execution. |
| `src/data/loader.py` | Multi-source portfolio ingestion layer supporting the bundled GitHub benchmark dataset (`data/sample/credit_risk_sample.csv`) and manual CSV uploads. |
| `src/engine.py` | High-speed vectorized NumPy (`np.select`) waterfall engine evaluating all 4C's simultaneously and capturing complete **ECOA / Reg B Adverse Action Codes**. |
| `src/mcp_server.py` | Schema-enforced **Model Context Protocol (MCP SDK v2)** server exposing deterministic 4C's underwriting rules, ECOA reason codes, and Human-in-the-Loop (HITL) escalation gates. |
| `architecture/calm-model.json` | **FINOS CALM 1.0** architecture-as-code specification defining system nodes, data flows, and compliance controls for regulatory auditability. |
| `src/data/repository.py` | Environment-aware SQLAlchemy audit persistence layer that logs simulation runs to local SQLite in sandbox mode or cloud **PostgreSQL** via `DATABASE_URL`. |
| `src/ai_analyst.py` | Optional **Google Gemini 2.5 Flash** Risk Copilot fed with Python pre-calculated metrics to prevent LLM arithmetic errors, with automatic rule-based fallback. |
| `src/reporting.py` | Branded **Tanakala AI Solutions** FPDF2 compliance report generator stamping policy IDs, UTC timestamps, bottleneck shares, and executive risk commentary. |
| `src/email_service.py` | Encrypted Gmail SMTP TLS dispatch pipeline delivering multi-part PDF audit briefings directly to underwriters and risk committees. |
| `src/ui_theme.py` | Global dark-mode UI styling (`#0b0f19`) and responsive branded sticky footer with direct portfolio and contact links. |

### Architecture & Workflow

```mermaid
flowchart TD
    subgraph User_And_Agent_Entry["User & Agentic Entry Layer"]
        A["app.py<br>Streamlit Command Center"]
        N["External AI Agents<br>(Google ADK / LangGraph)"]
        O["src/mcp_server.py<br>MCP SDK v2 Tool Server"]
        P["architecture/calm-model.json<br>FINOS CALM 1.0 Governance"]
        A e1@-->|"Select Portfolio Source"| B{"Data Ingestion Router"}
        A e2@-->|"Adjust Policy Sliders"| C["config/us_agency_2026_v1.yaml<br>Pydantic PolicyConfig"]
        A e16@-->|"Interactive MCP Sandbox"| O
        N e17@-->|"MCP Protocol (stdio)"| O
        P -.->|"Defines Controls & Topology"| O
    end

    subgraph Data_Ingestion_Layer["Portfolio Data Layer"]
        B e3@-->|"Default Benchmark"| D["data/sample/credit_risk_sample.csv<br>GitHub Repo Dataset"]
        B e4@-->|"Ad-Hoc Audit"| E["CSV File Upload<br>PortfolioDataLoader"]
    end

    subgraph Deterministic_Engine_Layer["Deterministic 4C's Underwriting Core"]
        D e5@-->|"Validated DataFrame"| F["src/engine.py<br>Vectorized NumPy 4C's Waterfall"]
        E e6@-->|"Validated DataFrame"| F
        C e7@-->|"Versioned Thresholds"| F
        O e18@-->|"Single-Loan Evaluation"| F
        F e8@-->|"Approve / Decline + ECOA Codes"| G["Portfolio Metrics & Bottlenecks<br>Python Exact Share Calculator"]
        O e19@-->|"Loan > \$766,550 or Borderline"| Q{"HITL Risk Gate"}
        Q e20@-->|"Escalate"| R["Senior Underwriter Queue<br>(trace_id Logged)"]
    end

    subgraph AI_Governance_Export_Layer["AI Copilot, Persistence & Distribution"]
        G e9@-->|"Gemini API Key?"| H{"Optional Gemini Copilot"}
        H e10@-->|"Active - Pre-Computed Ratios"| I["src/ai_analyst.py<br>Gemini 2.5 Flash Risk Memo"]
        H e11@-->|"No Key - Graceful Fallback"| J["Deterministic Rule Summary"]
        G e12@-->|"Commit Audit Ledger"| K["src/data/repository.py<br>SQLAlchemy SQLite / Postgres"]
        O e21@-->|"Persist MCP Trace"| K
        I e13@-->|"Executive Commentary"| L["src/reporting.py<br>Tanakala AI Audit PDF"]
        J e14@-->|"Rule Commentary"| L
        L e15@-->|"SMTP TLS Port 587"| M["src/email_service.py<br>Automated Email Dispatch"]
    end

    e1@{ animate: true }
    e2@{ animate: true }
    e3@{ animate: true }
    e4@{ animate: true }
    e5@{ animate: true }
    e6@{ animate: true }
    e7@{ animate: true }
    e8@{ animate: true }
    e9@{ animate: true }
    e10@{ animate: true }
    e11@{ animate: true }
    e12@{ animate: true }
    e13@{ animate: true }
    e14@{ animate: true }
    e15@{ animate: true }
    e16@{ animate: true }
    e17@{ animate: true }
    e18@{ animate: true }
    e19@{ animate: true }
    e20@{ animate: true }
    e21@{ animate: true }
```
### Key Capabilities

* **Policy-as-Code Governance:** Externalizes agency guidelines into `config/us_agency_2026_v1.yaml` and stamps every decision and PDF report with an immutable `Policy_Version`.
* **Complete ECOA / Regulation B Reason Codes:** Captures all triggered failure conditions (`R01_PRIOR_DEFAULT`, `R02_HIGH_DTI`, `R03_LOW_FICO`, `R04_HIGH_LTV`, `R05_SHORT_TENURE`) rather than short-circuiting on the first failed rule.
* **Agentic MCP Tooling & HITL Guardrails:** Exposes `evaluate_4cs_underwriting` and `get_recent_audit_runs` via **MCP Python SDK v2 (`MCPServer`)**, enforcing Pydantic input validation, `trace_id` audit logging, and automatic **Human-in-the-Loop (HITL)** escalation on jumbo (`>$766,550`) or borderline applications.
* **FINOS CALM 1.0 Architecture-as-Code:** Documents system topology and automated compliance controls (`ecoa-determinism`, `human-in-the-loop-gating`, `transport-security`) against the official FINOS CALM 1.0 meta-schema.
* **Zero-Hallucination AI Integration:** Runs 100% deterministically without an API key; when a **Google Gemini API key** is provided, Python pre-calculates exact decline percentages before generating executive policy recommendations.
* **One-Click Audit Distribution:** Export approved loan batches (`Approved_Batch.csv`), commit runs to an immutable SQLAlchemy ledger, download policy-stamped PDF certificates, or dispatch them via encrypted Gmail SMTP TLS directly from the sidebar.

## Repository Structure

```text
Moder-4C-s-Dynamic-Policy-Engine/
├── .github/workflows/
│   └── ci.yml                       # Automated Pytest boundary & MCP compliance CI
├── architecture/
│   └── calm-model.json              # FINOS CALM 1.0 architecture-as-code artifact
├── assets/
│   ├── desktop.png                  # Application dashboard preview
│   └── sample_audit_report.pdf      # Exported ECOA / Reg B compliance briefing
├── config/
│   └── us_agency_2026_v1.yaml       # Versioned US agency underwriting rules
├── data/
│   └── sample/
│       └── credit_risk_sample.csv   # Bundled benchmark mortgage portfolio
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── loader.py                # GitHub repo & CSV upload ingestion
│   │   └── repository.py            # SQLAlchemy audit ledger (SQLite/Postgres)
│   ├── ai_analyst.py                # Optional Gemini AI Risk Copilot + fallback
│   ├── email_service.py             # Gmail SMTP TLS PDF report dispatcher
│   ├── engine.py                    # Vectorized 4C's waterfall & ECOA reason engine
│   ├── mcp_server.py                # MCP Python SDK v2 server + HITL escalation gates
│   ├── reporting.py                 # Branded Tanakala AI FPDF2 audit generator
│   ├── schemas.py                   # Pydantic data contracts & range validation
│   └── ui_theme.py                  # Global dark-mode CSS & branded sticky footer
├── tests/
│   ├── test_engine.py               # Automated Pytest 4C's boundary test suite
│   └── test_mcp_server.py           # Automated Pytest MCP guardrail & HITL test suite
├── .gitignore
├── app.py                           # Main Streamlit command center
├── LICENSE
├── README.md
└── requirements.txt
```

## Installation & Local Setup

You can clone and run **Moder 4C's Dynamic Policy Engine & Simulator** locally across Windows, macOS, and Linux:

### 1. Clone the repository

```bash
git clone https://github.com
cd Moder-4C-s-Dynamic-Policy-Engine
```

### 2. Set up Python environment

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run automated boundary & MCP guardrail tests

```bash
pytest -v
```

### 4. Launch the application

```bash
streamlit run app.py
```

Open your browser and navigate to `http://localhost:8501`.

## License

This repository is licensed under the MIT License — Copyright (c) 2026 [SRINIVASTA](https://github.com/SRINIVASTA).

## Disclaimer

This software is engineered for underwriting policy simulation, quantitative risk analytics, and compliance sandbox testing. It does not constitute formal credit approval, financial advice, or legal lending determinations.

## ⭐ Support & Contribution

If you clone, test, or build upon this repository, please consider giving it a **Star (⭐)** on GitHub—it helps others discover the project and supports continued development.

* **Found a bug or have an idea?** Open an [Issue](https://github.com).
* **Want to improve the code?** Feel free to **Fork** this repository and submit a Pull Request.

* **Lead Architect & Developer:** [Srinivasta](https://github.com/SRINIVASTA)

### 🌐 Let’s Connect

[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:tasrinivass@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/srinivasta)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=website&logoColor=white)](https://srinivasta.github.io)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)

💡 Engineered with deterministic financial policy gates and zero-hallucination AI to bridge raw borrower data with audit-ready mortgage governance.
