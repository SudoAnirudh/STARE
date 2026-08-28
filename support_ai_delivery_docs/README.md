# Production-Grade AI for Technical Support & TAM Teams

This repository implements the four-part internship task:

1. Intelligent ticket triage
2. TAM account health summariser
3. Evaluation harness
4. Production design note

The solution uses only the provided synthetic dataset: 500 support tickets, 50 customer account summaries, and the product knowledge-base.

## Proposed stack

- Python 3.11+
- FastAPI for callable REST APIs
- Pydantic for structured outputs and validation
- Local/vector retrieval over the supplied Markdown knowledge base
- LLM provider behind a small model adapter
- pytest for deterministic/unit tests
- Optional Streamlit UI
- Optional GitHub Actions CI

## Entry points

```bash
pip install -r requirements.txt
python -m app
```

Suggested API endpoints:

- `POST /triage`
- `GET /accounts/{account_id}/health`
- `POST /evaluate`

## Core principle

Keep deterministic work in Python and use the LLM only where language understanding/synthesis is needed. Retrieval, filtering by account/date, schema validation, scoring, and evidence checks should be deterministic.

## Dataset rule

Do not add live customer data, web-scraped information, or external knowledge. All application knowledge must come from the supplied mock dataset.
