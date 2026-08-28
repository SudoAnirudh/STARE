# Technical Requirements Document

## 1. Architecture

```text
                    ┌─────────────────────┐
                    │ FastAPI / CLI / UI  │
                    └──────────┬──────────┘
                               │
              ┌────────────────┴────────────────┐
              │                                 │
       Ticket Triage                      TAM Health
              │                                 │
      ┌───────▼────────┐               ┌────────▼────────┐
      │ Input validator│               │ Account loader  │
      └───────┬────────┘               └────────┬────────┘
              │                                 │
      ┌───────▼────────┐               ┌────────▼────────┐
      │ KB retrieval   │               │ 90-day filter   │
      └───────┬────────┘               └────────┬────────┘
              │                                 │
      ┌───────▼────────┐               ┌────────▼────────┐
      │ LLM classifier │               │ Evidence/risk   │
      └───────┬────────┘               │ extraction      │
              │                         └────────┬────────┘
      ┌───────▼────────┐                        │
      │ Schema checker │               ┌────────▼────────┐
      └───────┬────────┘               │ LLM synthesis   │
              │                         └────────┬────────┘
              ▼                                  ▼
        Structured JSON                    Deterministic brief

                  ┌────────────────────────────┐
                  │ Evaluation Harness         │
                  │ rules + semantic judge     │
                  └────────────────────────────┘
```

## 2. Data layer

Recommended normalized models:

### Ticket
- ticket_id
- account_id
- created_at
- subject
- body
- optional metadata supplied by dataset

### Account
- account_id
- account summary fields from the dataset

### Knowledge document
- doc_id
- title
- path
- content
- chunk_id
- metadata

Do not invent fields that are not present in the supplied dataset; map the real dataset into these concepts during ingestion.

## 3. Retrieval

Use the supplied Markdown KB only.

Recommended MVP:
1. Parse Markdown documents.
2. Split into semantic chunks.
3. Store chunk text and metadata.
4. Build embeddings/vector index.
5. Retrieve top-k candidates for the ticket.
6. Optionally rerank using lexical overlap.
7. Pass only relevant chunks to the classifier.

A lexical fallback can make the system easier to run offline.

## 4. Task 1 pipeline

```text
raw input
→ validation
→ normalize subject/body
→ retrieve KB
→ LLM structured classification
→ schema validation
→ evidence/KB verification
→ responder recommendation
→ response draft
```

The LLM must return strict JSON matching a Pydantic model.

## 5. Task 2 pipeline

```text
account_id
→ load account
→ filter tickets by account_id
→ deterministic last-90-days selection
→ identify risk/evidence candidates
→ LLM synthesis
→ validate 3-section schema
→ verify every risk has ticket_id + direct quote
→ deterministic formatting
```

Set temperature to 0 where supported. Also sort tickets and evidence deterministically before prompting.

## 6. API

### POST /triage

Request:
```json
{"subject":"...", "body":"..."}
```

Response:
```json
{
  "product_area": "...",
  "issue_category": "...",
  "urgency": "P1",
  "reasoning": "...",
  "known_issue_match": true,
  "kb_matches": [],
  "recommended_team": "...",
  "draft_response": "..."
}
```

### GET /accounts/{account_id}/health

Returns:
```json
{
  "account_id": "...",
  "executive_summary": "...",
  "open_risks": [],
  "talking_points": []
}
```

## 7. Reliability

- Pydantic validation
- bounded retries for malformed LLM JSON
- maximum prompt/context size
- retrieval top-k limit
- explicit “insufficient evidence” state
- logging without raw sensitive content
- request IDs
- timeout handling

## 8. Security

- `.env` for secrets
- `.env.example` only contains variable names
- never commit API keys
- avoid sending unnecessary account/ticket fields to an external LLM
- for real deployment, use a private/self-hosted model or approved enterprise endpoint when data sensitivity requires it
