# 🏦 Moder 4C's Dynamic Policy Engine & Simulator

An enterprise mortgage underwriting and regulatory audit platform (`Credit`, `Capacity`, `Collateral`, `Capital`) built with **Policy-as-Code**, vectorized NumPy logic gates, immutable SQLAlchemy audit logging, automated **Tanakala AI** PDF compliance reporting, and an optional **Google Gemini AI Risk Copilot**.

## About

**Moder 4C's Dynamic Policy Engine & Simulator** eliminates manual underwriting bottlenecks and spreadsheet drift by decoupling US residential mortgage policy rules from application logic. Every loan batch is deterministically evaluated against versioned agency thresholds (`FNMA-4C-2026.1`), capturing **all** triggered **ECOA / Regulation B Adverse Action Codes** (`R01`–`R05`) alongside pre-calculated bottleneck analytics and encrypted SMTP TLS report dispatch.

Built and maintained by [@SRINIVASTA](https://github.com/SRINIVASTA), this repository hosts a dark-themed Streamlit command center, a Pydantic-validated Policy-as-Code configuration layer, a high-speed vectorized 4C's evaluation engine, an environment-aware SQLite/PostgreSQL audit ledger, and a zero-hallucination Gemini 2.5 Flash risk analyst with deterministic fallback.

<img src="assets/desktop.png" alt="Moder 4C's Dynamic Policy Engine Dashboard">

## Modules in this repo

| Module | Description |
| :--- | :--- |
| `src/schemas.py` | Pydantic data contracts (`PolicyConfig`, `LoanApplication`) enforcing strict numeric bounds (`FICO`, `DTI`, `LTV`, `Tenure`) before underwriting execution. |
| `src/data/loader.py` | Multi-source portfolio ingestion layer supporting the bundled GitHub benchmark dataset (`data/sample/credit_risk_sample.csv`) and manual CSV uploads. |
| `src/engine.py` | High-speed vectorized NumPy (`np.select`) waterfall engine evaluating all 4C's simultaneously and capturing complete **ECOA / Reg B Adverse Action Codes**. |
| `src/data/repository.py` | Environment-aware SQLAlchemy audit persistence layer that logs simulation runs to local SQLite in sandbox mode or cloud **PostgreSQL** via `DATABASE_URL`. |
| `src/ai_analyst.py` | Optional **Google Gemini 2.5 Flash** Risk Copilot fed with Python pre-calculated metrics to prevent LLM arithmetic errors, with automatic rule-based fallback. |
| `src/reporting.py` | Branded **Tanakala AI Solutions** FPDF2 compliance report generator stamping policy IDs, UTC timestamps, bottleneck shares, and executive risk commentary. |
| `src/email_service.py` | Encrypted Gmail SMTP TLS dispatch pipeline delivering multi-part PDF audit briefings directly to underwriters and risk committees. |
| `src/ui_theme.py` | Global dark-mode UI styling (`#0b0f19`) and responsive branded sticky footer with direct portfolio and contact links. |

### Architecture & Workflow

```mermaid
flowchart TD
    subgraph User_Interface_Layer["User Interface & Control Layer"]
        A["app.py<br>Streamlit Command Center"] e1@-->|"Select Portfolio Source"| B{"Data Ingestion Router"}
        A e2@-->|"Adjust Policy Sliders"| C["config/us_agency_2026_v1.yaml<br>Pydantic PolicyConfig"]
    end

    subgraph Data_Ingestion_Layer["Portfolio Data Layer"]
        B e3@-->|"Default Benchmark"| D["data/sample/credit_risk_sample.csv<br>GitHub Repo Dataset"]
        B e4@-->|"Ad-Hoc Audit"| E["CSV File Upload<br>PortfolioDataLoader"]
    end

    subgraph Deterministic_Engine_Layer["Deterministic 4C's Underwriting Core"]
        D e5@-->|"Validated DataFrame"| F["src/engine.py<br>Vectorized NumPy 4C's Waterfall"]
        E e6@-->|"Validated DataFrame"| F
        C e7@-->|"Versioned Thresholds"| F
        F e8@-->|"Approve / Decline + ECOA Codes"| G["Portfolio Metrics & Bottlenecks<br>Python Exact Share Calculator"]
    end

    subgraph AI_Governance_Export_Layer["AI Copilot, Persistence & Distribution"]
        G e9@-->|"Gemini API Key?"| H{"Optional Gemini Copilot"}
        H e10@-->|"Active - Pre-Computed Ratios"| I["src/ai_analyst.py<br>Gemini 2.5 Flash Risk Memo"]
        H e11@-->|"No Key - Graceful Fallback"| J["Deterministic Rule Summary"]
        G e12@-->|"Commit Audit Ledger"| K["src/data/repository.py<br>SQLAlchemy SQLite / Postgres"]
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
```

### Key Capabilities

* **Policy-as-Code Governance:** Externalizes agency guidelines into `config/us_agency_2026_v1.yaml` and stamps every decision and PDF report with an immutable `Policy_Version`.
* **Complete ECOA / Regulation B Reason Codes:** Captures all triggered failure conditions (`R01_PRIOR_DEFAULT`, `R02_HIGH_DTI`, `R03_LOW_FICO`, `R04_HIGH_LTV`, `R05_SHORT_TENURE`) rather than short-circuiting on the first failed rule.
* **Zero-Hallucination AI Integration:** Runs 100% deterministically without an API key; when a **Google Gemini API key** is provided, Python pre-calculates exact decline percentages before generating executive policy recommendations.
* **One-Click Audit Distribution:** Export approved loan batches (`Approved_Batch.csv`), commit runs to an immutable SQLAlchemy ledger, download policy-stamped PDF certificates, or dispatch them via encrypted Gmail SMTP TLS directly from the sidebar.

## Repository Structure

```text
Moder-4C-s-Dynamic-Policy-Engine/
├── .github/workflows/
│   └── ci.yml                       # Automated Pytest boundary & compliance CI
├── assets/
│   └── desktop.png                  # Application dashboard preview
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
│   ├── reporting.py                 # Branded Tanakala AI FPDF2 audit generator
│   ├── schemas.py                   # Pydantic data contracts & range validation
│   └── ui_theme.py                  # Global dark-mode CSS & branded sticky footer
├── tests/
│   └── test_engine.py               # Automated Pytest boundary test suite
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

### 3. Run automated boundary tests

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

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:tasrinivass@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/srinivasta)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=website&logoColor=white)](https://srinivasta.github.io)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)

💡 Engineered with deterministic financial policy gates and zero-hallucination AI to bridge raw borrower data with audit-ready mortgage governance.
