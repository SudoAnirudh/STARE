# Architecture Decision Record

## Decision

Use a modular, API-first architecture with deterministic Python orchestration around an LLM.

## Components

### API layer
FastAPI endpoints validate requests and call application services.

### Data layer
Loads the provided synthetic tickets and account summaries. It owns filtering and date calculations.

### Retrieval layer
Indexes only the supplied Markdown knowledge base and returns traceable chunks.

### LLM adapter
A provider-neutral interface:

```text
generate_structured(prompt, schema, temperature=0)
```

This prevents provider-specific code from leaking through the application.

### Triage service
Coordinates retrieval → classification → validation → response draft.

### Account health service
Coordinates account lookup → 90-day filtering → evidence extraction → synthesis → verification.

### Evaluation service
Runs test cases, applies deterministic checks and optional LLM-as-judge checks, then writes a report.

## Key design choices

### RAG over dumping the whole KB
Retrieval keeps context small and makes the matched source explicit.

### Deterministic filtering outside the LLM
The application, not the model, decides which tickets belong to an account and which fall inside the 90-day window.

### Evidence before synthesis
Risk candidates are grounded in ticket records before the final prose is generated.

### Structured output
Pydantic schemas make downstream behavior predictable and testable.

### Provider abstraction
The model can be swapped without changing the API/service layers.

## Scaling

At 10× ticket volume, the first pressure points are retrieval/index size, account-history queries, and LLM token volume. Move from in-memory filtering to indexed storage, precompute embeddings, cache retrieval results, and batch evaluation jobs. Keep the API stateless so replicas can scale horizontally.
