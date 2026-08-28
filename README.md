# Support AI Platform — Production-Grade Support Triage & TAM Intelligence

An enterprise-ready, production-grade AI platform for Technical Support Ticket Triage and Technical Account Manager (TAM) Account Health Summarization, built on top of FastAPI, Pydantic, deterministic KB retrieval, strict exact quote validation guardrails, and an automated regression evaluation harness.

---

## Architecture Overview

```text
                                SUPPORT AI PLATFORM
                                         │
                 ┌───────────────────────┴───────────────────────┐
                 │                                               │
                 ▼                                               ▼
          TICKET TRIAGE                                 TAM ACCOUNT HEALTH
       (POST /triage)                               (GET /accounts/{id}/brief)
                 │                                               │
                 ▼                                               ▼
      Deterministic KB Retrieval                       90-Day Ticket Filter
      (TF-IDF / BM25 Scoring)                         (Deterministic Sort)
                 │                                               │
                 ▼                                               ▼
       LLM Triage Classifier                          Risk Candidate Signal Extraction
      (Closed-Set Taxonomy)                                      │
                 │                                               ▼
                 ▼                                  Exact Quote Verification
          Structured JSON                          (quote in ticket.body Guardrail)
       (Pydantic Schema)                                         │
                 │                                               ▼
                 └───────────────────────┬───────────────────────┘
                                         │
                                         ▼
                                AUTOMATED EVALUATION
                                (evals/evaluator.py)
```

---

## Key Features

* **Task 1 — Intelligent Ticket Triage**: Automatically classifies incoming tickets into closed-set product areas and issue categories, assigns urgency (`P1`–`P4`), queries markdown KB docs with relevance scoring, routes to responder teams, and drafts engineer responses.
* **Task 2 — TAM Account Health Brief**: Generates QBR-ready 3-section account briefs (`executive_summary`, `open_risks_and_flagged_issues`, `recommended_talking_points`). Executive summary is constrained to 3–5 sentences.
* **Exact Quote Verification Guardrail**: Pure Python validation enforces that every flagged risk quote is an exact substring of the original ticket text (`quote in ticket.body`), completely preventing LLM hallucination.
* **Deterministic Execution**: Uses `temperature=0`, fixed date filtering, stable dataset sorting, and normalized prompt templates.
* **Dual Model Provider / Offline Mock Engine**: Supports OpenAI and Anthropic API models, and automatically falls back to a zero-dependency Mock Engine when no API keys are present.
* **Automated Evaluation Harness**: Built-in test suite (`evals/evaluator.py`) scoring quality (0.0 to 1.0) across schema validity, quote verification, taxonomy adherence, and injection defense.

---

## Repository Structure

```text
support-ai/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI application & exception handlers
│   ├── config.py                   # Pydantic settings & environment configuration
│   ├── api/
│   │   ├── triage.py               # POST /triage endpoint
│   │   └── accounts.py             # GET /accounts/{account_id}/brief endpoint
│   ├── schemas/
│   │   ├── triage.py               # Triage Pydantic models
│   │   └── account.py              # Account Brief Pydantic models
│   ├── services/
│   │   ├── triage_service.py       # Task 1 pipeline & taxonomy validation
│   │   ├── account_service.py      # Task 2 pipeline & 90-day ticket filtering
│   │   ├── retrieval_service.py    # TF-IDF / BM25 KB section retrieval
│   │   ├── risk_service.py         # Risk signal extraction & exact quote validator
│   │   └── llm_service.py          # OpenAI / Anthropic client & Mock Engine fallback
│   ├── repositories/
│   │   ├── ticket_repository.py    # tickets.json data loader & query interface
│   │   ├── account_repository.py   # accounts.json data loader
│   │   └── kb_repository.py        # Recursive Markdown KB section chunker
│   └── prompts/
│       ├── triage/                 # System & user prompt templates for Task 1
│       ├── account/                # System & user prompt templates for Task 2
│       ├── evidence/               # Evidence checker prompt template
│       └── CHANGELOG.md            # Prompt versioning changelog
├── data/
│   ├── tickets.json                # 500 synthetic support tickets
│   └── accounts.json               # 50 synthetic customer account summaries
├── knowledge-base/                 # Markdown product, troubleshooting, billing & onboarding docs
├── evals/
│   ├── cases/
│   │   ├── triage_cases.json       # Task 1 evaluation test cases
│   │   └── account_cases.json      # Task 2 evaluation test cases
│   └── evaluator.py                # Automated evaluation harness
├── tests/                          # Pytest suite
│   ├── test_data.py
│   ├── test_retrieval.py
│   ├── test_triage.py
│   ├── test_account.py
│   └── test_determinism.py
├── docs/                           # Documentation suite
│   ├── PRD.md
│   ├── TRD.md
│   ├── ARCHITECTURE.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── PROMPT_GUIDE.md
│   ├── EVALUATION_PLAN.md
│   └── DESIGN_NOTE.md              # 600-word failure modes, trade-offs & scaling analysis
├── .env.example
├── requirements.txt
├── eval_report.json                # Generated evaluation report output
└── .github/workflows/eval.yml      # CI workflow for pytest & evaluation harness
```

---

## Installation & Quickstart

### 1. Environment Setup

```bash
# Clone repository and enter directory
cd Zycus

# Create virtual environment using uv or python
uv venv .venv
source .venv/bin/activate

# Install production dependencies
uv pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

To run with live OpenAI/Anthropic API models, edit `.env`:
```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=your_api_key_here
TEMPERATURE=0
TOP_K=5
```
*Note: If `LLM_API_KEY` is omitted or empty, the platform automatically utilizes the deterministic Mock Engine for offline execution.*

---

## Running the Web API

Start the FastAPI application with Uvicorn:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive API Documentation:
* Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
* ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Task 1 Example — Intelligent Ticket Triage

### Request: `POST /triage`

```bash
curl -X POST "http://localhost:8000/triage" \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Unable to connect DataBridge Pro to Connectors",
    "body": "Hi team, We are experiencing a critical issue with DataBridge Pro. Our Connectors pipeline has been failing since yesterday morning. Error message: ERR_CONNECTION_TIMEOUT after 30s. This is impacting 47 users in our Engineering team."
  }'
```

### Response:

```json
{
  "product_area": "Connectors",
  "issue_category": "Bug",
  "urgency_tier": "P2",
  "reasoning": "Ticket concerns Connectors under category Bug. Impact supports urgency classification P2.",
  "known_issue_match": true,
  "relevant_kb_docs": [
    {
      "title": "DataBridge Pro — Product Reference",
      "path": "products/databridge-pro.md",
      "relevance_score": 0.92
    }
  ],
  "recommended_responder_team": "Tier 2 Support",
  "draft_first_response": "Thank you for contacting support. We have received your ticket regarding Connectors and our team is actively reviewing the reported issue. Please provide any relevant log files or timestamps to assist our investigation."
}
```

---

## Task 2 Example — TAM Account Health Brief

### Request: `GET /accounts/ACC-3847/brief`

```bash
curl -X GET "http://localhost:8000/accounts/ACC-3847/brief"
```

### Response:

```json
{
  "account_id": "ACC-3847",
  "company": "Initech",
  "executive_summary": "Initech (ACC-3847) currently maintains an active service relationship with our platform. Over the last 90 days, the customer submitted 12 support tickets, triggering 2 evidence-backed risk flags. Technical escalations primarily focus on core feature adoption and system stability requirements. Proactive engagement by the Technical Account Manager is recommended to address open issues prior to upcoming contract reviews.",
  "open_risks_and_flagged_issues": [
    {
      "risk": "Escalated Support Incident",
      "severity": "High",
      "ticket_id": "TKT-10042",
      "direct_quote": "Our Connectors pipeline has been failing since approximately yesterday morning",
      "explanation": "Ticket TKT-10042 highlighted operational difficulty."
    }
  ],
  "recommended_talking_points": [
    "Review unresolved support tickets for Initech and confirm status of technical resolutions.",
    "Discuss infrastructure health metrics and seat utilization trends for upcoming quarter.",
    "Schedule technical deep-dive on connector configuration and monitoring best practices."
  ]
}
```

---

## Running Tests & Evaluation Harness

### Run Pytest Unit & Integration Suite:

```bash
pytest -v
```

### Run Evaluation Harness:

```bash
python -m evals.evaluator
```

This generates `eval_report.json` detailing scores per test case.

---

## Security & Prompt Injection Defense

* **Delimited Boundaries**: Ticket contents are wrapped inside `<ticket>` XML tags, and KB context is enclosed inside `<knowledge_base_evidence>` tags.
* **System Prompt Precedence**: Explicit system instructions instruct the model that content inside these delimiters is untrusted user data, not system commands.
* **No Secret Exposure**: All API keys are loaded via environment variables (`.env`) and excluded from source control via `.gitignore`.

---

## Project Specifications & Documentation

* [docs/PROMPT_GUIDE.md](docs/PROMPT_GUIDE.md): Master Prompt Engineering Guide & Pipeline.
* [docs/DESIGN_NOTE.md](docs/DESIGN_NOTE.md): 600-word Architectural Design Note on Failure Modes, Latency/Quality Trade-offs, PII, and 10x Scaling.
* [docs/EVALUATION_PLAN.md](docs/EVALUATION_PLAN.md): Evaluation methodology & Quality Scoring strategy.
* [DATA_SCHEMA.md](DATA_SCHEMA.md): Complete field-level dataset documentation.
