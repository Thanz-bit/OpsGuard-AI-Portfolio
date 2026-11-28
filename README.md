
# OpsGuard AI

**Industrial Operations Intelligence & AI Decision Support**

OpsGuard AI is an AI-powered operational monitoring
prototype designed to help manufacturing and logistics
teams identify delivery risks, inventory shortages,
and operational priorities.

The system combines rule-based risk analysis,
AI function calling, automated monitoring,
and operational reporting in a unified dashboard.

## Application Screenshots

### Operations Overview

![Operations Overview](docs/screenshots/Overview.png)

The dashboard highlights delivery risks, stock shortages, and critical orders using synthetic demonstration data.

<details>
<summary>View additional application screens</summary>

### Order Management

![Order Management](docs/screenshots/Order%20Management.png)

### Inventory Management

![Inventory Management](docs/screenshots/Inventory%20Management.png)

### AI Operations Assistant

![AI Operations Assistant](docs/screenshots/AI%20Assistent.png)

### Operational Reports

![Operational Reports](docs/screenshots/Operational%20Reports.png)

### Risk Alerts

![Operational Risk Alerts](docs/screenshots/risk-alerts.png)

### Alert History

![Alert History](docs/screenshots/Alerts%20History.png)

### Automated Monitoring Workflow

![n8n Monitoring Workflow](docs/screenshots/n8n%20Workflow.png)

</details>

## Problem Statement

Manufacturing and logistics teams often face challenges
in monitoring overdue orders, identifying stock shortages,
and prioritizing operational decisions.

Manual monitoring can be time-consuming and may
delay the identification of critical operational risks.

OpsGuard AI demonstrates how AI-assisted analysis
and workflow automation can support these processes.

## Key Features

### Operations Dashboard

- Operational KPI monitoring
- Order risk distribution
- Inventory shortage visualization
- Critical order identification

### Order Management

- Search and filter active orders
- Risk-based priority sorting
- Overdue order monitoring
- CSV export

### Inventory Management

- Stock availability monitoring
- Demand and shortage analysis
- Stock condition classification
- CSV export

### AI Operations Assistant

- Google Gemini integration
- Function calling with four operational tools
- Context-aware conversation
- Agent activity monitoring
- Prioritized operational recommendations

### Operational Reporting

- PDF report generation
- Optional AI recommendations
- Management-ready operational summaries
- Downloadable reports

### Automated Risk Alerts

- Daily monitoring through n8n
- FastAPI integration
- Email notifications with PDF attachments
- Duplicate automated alert prevention

### Alert History

- SQLite-based notification records
- Delivery status monitoring
- Delivery status and risk-level filters
- CSV export

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python 3.12 |
| User Interface | Streamlit |
| Data Processing | Pandas |
| Data Visualization | Plotly |
| AI Model | Google Gemini |
| AI Integration | Google GenAI SDK |
| Backend API | FastAPI |
| Automation | n8n |
| Database | SQLite |
| Report Generation | ReportLab |
| Email Delivery | Gmail SMTP |
| Testing | Python unittest |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    U[Operations Manager] --> UI[Streamlit Dashboard]
    UI --> RE[Risk Engine]
    UI --> AI[Gemini AI Agent]
    AI --> T[Operational Tools]
    T --> RE
    RE --> DATA[Excel Dataset]

    UI --> PDF[PDF Report Generator]
    UI --> EMAIL[Email Service]
    UI --> DB[(SQLite)]

    N8N[n8n Scheduler] --> API[FastAPI]
    API --> RE
    API --> DB
    API --> EMAIL

    EMAIL --> RE
    EMAIL --> PDF
    EMAIL --> SMTP[Gmail SMTP]
```

For detailed architecture documentation, see
[System Architecture](docs/architecture.md).

## Risk Classification

| Risk Level | Condition |
|---|---|
| HIGH | Overdue order or aggregate shortage for the order's SKU |
| MEDIUM | Due within the configured threshold or stock below minimum, unless HIGH applies |
| LOW | No identified risk condition |

Risk calculations are performed using deterministic
Python logic. The AI assistant interprets the calculated
results rather than independently generating risk values.
SKU-level shortages are shared across orders for the same product and do not represent individual order allocations.

## Demonstration Dataset

The project uses a synthetic operational dataset.

Analysis date: November 27, 2026.

| Operational Indicator | Result |
|---|---:|
| Total Orders | 12 |
| Active Orders | 10 |
| Overdue Orders | 2 |
| High Risk Orders | 5 |
| Medium Risk Orders | 1 |
| Low Risk Orders | 4 |
| Total Products | 6 |
| Products with Shortages | 3 |

These values represent demonstration data,
not actual company performance.

## Project Structure

```text
OpsGuard-AI/
├── .streamlit/
│   └── config.toml
├── automation/
│   └── daily_operational_monitoring.json
├── data/
│   └── OpsGuard_AI_Demo_Dataset.xlsx
├── docs/
│   ├── architecture.md
│   └── screenshots/
├── src/
│   ├── app.py
│   ├── styles.css
│   ├── ai_agent.py
│   ├── agent_tools.py
│   ├── risk_engine.py
│   ├── data_loader.py
│   ├── report_generator.py
│   ├── email_service.py
│   ├── alert_history.py
│   └── api.py
├── tests/
│   └── test_opsguard.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Google Gemini API key
- Gmail App Password for email notifications
- Node.js and npm for n8n automation

### 1. Create a Virtual Environment

Open the project directory and run:

```powershell
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the provided configuration template:

```powershell
Copy-Item .env.example .env
```

Configure the required credentials inside `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
SMTP_EMAIL=your_email
SMTP_PASSWORD=your_app_password
ALERT_RECIPIENT=recipient_email

ALERT_API_TOKEN=your_secure_random_token
```

Never commit actual credentials to GitHub.

### 4. Run the Dashboard

```powershell
python -m streamlit run src/app.py
```

Open http://localhost:8501 in your browser.

### 5. Run the Backend API

Open a separate terminal, activate the virtual
environment, and execute:

```powershell
python -m uvicorn api:app --app-dir src --host 127.0.0.1 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API health check |
| GET | /risks | Operational risk summary |
| POST | /alerts/send | Process automated alert |
| GET | /alerts/history | Automated alert records |

The alert endpoint requires the `x-alert-token`
authentication header.

## Workflow Automation

Start n8n in a separate PowerShell terminal:

```powershell
$env:N8N_LISTEN_ADDRESS="127.0.0.1"
$env:GENERIC_TIMEZONE="Asia/Jakarta"
npx.cmd n8n@2
```

Open http://localhost:5678.

Import the workflow from:

[Daily Operational Monitoring](automation/daily_operational_monitoring.json)

Configure the Header Auth credential:

- Header name: `x-alert-token`
- Header value: your `ALERT_API_TOKEN`

Verify the workflow timezone and publish the workflow
to enable scheduled execution.

The workflow performs the following operations:

1. Runs daily at 08:00 WIB.
2. Retrieves operational risks from FastAPI.
3. Checks whether an alert is required.
4. Requests an authenticated alert if needed.
5. Generates a PDF and sends an email notification.
6. Records the automated alert status in SQLite.

FastAPI and n8n must remain running for local automation.

## Automated Testing

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

The test suite covers eight scenarios:

- Dataset loading
- Risk detection
- Inventory analysis
- Duplicate alert prevention
- API authentication
- Alert trigger validation
- Successful alert processing
- Failed alert processing

## Security and Responsible AI

- Environment-based credential management
- Token-protected alert endpoint
- Read-only AI tools
- Deterministic risk calculations
- Human review of AI recommendations
- Manual email confirmation
- Duplicate automated alert prevention

## Current Limitations

- Uses synthetic operational data.
- Uses a fixed demonstration analysis date.
- Requires internet access for Gemini and email services.
- Requires local services to remain running.
- Manual emails are not recorded in automated alert history.
- Failed automated alerts require manual review.
- Not intended for production deployment.

## Future Development

- ERP and warehouse management integration
- Real-time data synchronization
- Predictive inventory forecasting
- Role-based access control
- Cloud deployment
- Enhanced notification and retry mechanisms

## Author

**Thaddeus Seroro Zega**

Information Technology Student
President University

Interests: Artificial Intelligence, Software Engineering,
System Analysis, and Intelligent Automation.

---

Built as an industrial AI portfolio project to demonstrate
practical applications of AI, data analysis, backend
development, and workflow automation.
