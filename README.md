# AI-Powered Competitive Analysis System

## 1. Project Overview

An AI-powered competitive intelligence platform that researches a company and two competitors, analyzes their market positioning, and generates a structured competitive analysis report.

The system uses FastAPI for backend APIs, PostgreSQL for persistent storage, n8n for workflow automation, Tavily for web research, and Google Gemini for AI-powered analysis.

Each customer can independently submit analysis requests, access their own reports, connect a Gmail account, and receive reports through email.

## 2. Technology Stack

- Python 3.10+
- FastAPI
- PostgreSQL
- SQLAlchemy
- n8n
- Tavily Search API
- Google Gemini API
- Gmail API and OAuth 2.0
- Docker and Docker Compose
- JWT Authentication
- Argon2 password hashing

## 3. Architecture

1. Customer registers and logs in through FastAPI.
2. Customer submits a company and two competitors.
3. FastAPI stores the request in PostgreSQL.
4. FastAPI triggers the n8n webhook.
5. n8n fetches website information and performs web research through Tavily.
6. Gemini generates the competitive analysis.
7. n8n validates the generated report.
8. n8n sends the report to the FastAPI callback endpoint.
9. FastAPI stores the report in PostgreSQL.
10. Customer retrieves the report and can send it through their connected Gmail account.

## 4. Main Features

- User registration and JWT authentication.
- Customer-specific analysis requests.
- Automated website research.
- Tavily-powered web search.
- Gemini-powered competitive analysis.
- Structured JSON reports.
- Analysis status tracking.
- Customer-level report isolation.
- Gmail OAuth integration.
- Encrypted OAuth token storage.
- Email delivery tracking.
- Workflow callback validation.
- Separate analysis and email delivery statuses.

## 5. Project Structure

```text
competitive-analysis/
├── app/
│   ├── core/
│   ├── database/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── n8n/
│   └── competitive_analysis_workflow.json
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 6. Prerequisites

- Python 3.10 or newer.
- Docker and Docker Compose.
- n8n.
- Google Gemini API key.
- Tavily API key.
- Google Cloud OAuth credentials for Gmail integration.

## 7. Installation and Configuration

Clone the repository:

```bash
git clone https://github.com/NishantK1997/competitive-analysis-system.git
cd competitive-analysis-system
```

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your environment file:

```bash
cp .env.example .env
```

Configure the following values in `.env`:

| Variable | Purpose |
|---|---|
| DATABASE_URL | PostgreSQL connection string |
| POSTGRES_PASSWORD | PostgreSQL password used by Docker Compose |
| GEMINI_API_KEY | Google Gemini API key |
| N8N_WEBHOOK_URL | n8n workflow webhook URL |
| N8N_CALLBACK_SECRET | Secret used to authenticate n8n callbacks |
| SECRET_KEY | JWT signing secret |
| GOOGLE_CLIENT_ID | Google OAuth client ID |
| GOOGLE_CLIENT_SECRET | Google OAuth client secret |
| GOOGLE_REDIRECT_URI | Gmail OAuth callback URL |
| TOKEN_ENCRYPTION_KEY | Fernet key for encrypting OAuth tokens |
| N8N_ENCRYPTION_KEY | n8n credential encryption key |

Use unique, strong secrets in your own environment. Never commit `.env`.

## 8. Start Services

Start PostgreSQL and n8n:

```bash
docker compose up -d
```

Check container status:

```bash
docker compose ps
```

Start FastAPI:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation:

http://localhost:8000/docs

n8n interface:

http://localhost:5678

Health check:

http://localhost:8000/health

## 9. n8n Workflow Setup

1. Open the n8n interface.
2. Import `n8n/competitive_analysis_workflow.json`.
3. Configure the Tavily API credential.
4. Configure the Google Gemini credential.
5. Verify the webhook path: `competitive-analysis`.
6. Configure the FastAPI callback URL and callback secret.
7. Activate the workflow.
8. Ensure the webhook URL in `.env` matches the active n8n webhook URL.

The exported workflow contains placeholders for sensitive configuration. Credentials must be configured separately in n8n.

For Docker-to-host communication on Linux, the callback URL may use the Docker host gateway address configured in the workflow. Update it according to your deployment environment.

## 10. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/auth/register` | Register customer |
| POST | `/auth/login` | Customer login |
| GET | `/auth/me` | Current customer details |
| POST | `/analysis` | Submit analysis request |
| GET | `/analysis/{id}` | Get analysis status |
| GET | `/analysis/{id}/report` | Retrieve structured report |
| GET | `/analysis/{id}/report/markdown` | Retrieve Markdown report |
| POST | `/analysis/{id}/send-email` | Send report through Gmail |
| POST | `/workflow/test` | Test workflow connection |

## 11. Gmail OAuth Integration

Customers connect their own Gmail accounts through Google OAuth 2.0.

Google Cloud configuration requires:

- Gmail API enabled.
- OAuth consent screen configured.
- OAuth client credentials created.
- Authorized redirect URI matching `GOOGLE_REDIRECT_URI`.

The application stores encrypted OAuth tokens and uses the connected customer's Gmail account to send reports.

Email delivery records track sender, recipient, status, timestamp, and error information.

## 12. Customer Data Isolation

Every analysis and report is associated with a customer ID.

Protected API endpoints verify ownership before returning analysis or report information. A customer cannot access another customer's analysis through the protected endpoints.

The same backend and n8n workflow support multiple customers.

## 13. Report Contents

Generated reports are designed to contain:

- Executive summary.
- Company and competitor profiles.
- Comparative analysis.
- Competitive strengths and weaknesses.
- Market positioning.
- Opportunities and threats.
- Strategic recommendations.
- Research source URLs.
- Risks and limitations.

## 14. Error Handling and Security

- Request validation through FastAPI and Pydantic.
- Password hashing using Argon2.
- JWT-based authentication.
- Customer-level data access checks.
- Protected n8n callback endpoint.
- Encrypted Gmail OAuth tokens.
- Environment-based secret configuration.
- Separate analysis and email delivery statuses.
- Error tracking for failed operations.

## 15. Notes

- n8n credentials are not included in the exported workflow.
- API keys and OAuth credentials must be configured independently.
- The application currently uses local development URLs; production deployments require appropriate HTTPS URLs and security configuration.
- PDF report generation and scheduled competitor monitoring are possible future enhancements.

## 16. License

This project was developed as a practical backend and workflow automation assignment.