# Implementation Plan

## Phase 0 — Dataset inspection

1. Download/open the starter dataset from the provided Drive folder.
2. Identify exact filenames, schemas, column names, date formats, and KB document structure.
3. Write an ingestion adapter without modifying source data.
4. Add a small data validation command.

**Output:** reproducible local dataset loader.

## Phase 1 — Project skeleton

Create:

```text
app/
  api/
  core/
  data/
  models/
  prompts/
  retrieval/
  services/
  evaluation/
tests/
docs/
scripts/
```

Add `requirements.txt`, `.env.example`, `.gitignore`, and a single documented entry point.

## Phase 2 — Knowledge-base retrieval

- Parse all Markdown files.
- Chunk with stable IDs.
- Build local index.
- Implement `retrieve(query, top_k)`.
- Return document ID/title/chunk/evidence.

Acceptance: the retrieval result is traceable to the original KB document.

## Phase 3 — Task 1

Implement:
- input model
- classifier prompt
- structured output model
- KB match
- team recommendation
- response drafting
- endpoint/CLI

Acceptance: five representative tickets produce valid structured results.

## Phase 4 — Task 2

Implement:
- account lookup
- 90-day deterministic filtering
- evidence extraction
- risk classification
- synthesis prompt
- quote verification
- endpoint/CLI

Acceptance: every reported risk contains a ticket reference and exact quote from the source ticket.

## Phase 5 — Evaluation harness

Create ≥5 tests for each task.

Example Task 1 tests:
1. clear high-severity ticket
2. clear low-severity ticket
3. known KB issue
4. ambiguous ticket
5. adversarial/incomplete ticket

Example Task 2 tests:
1. healthy account
2. account with repeated incidents
3. account with explicit escalation language
4. account with sparse history
5. incomplete/adversarial account

Scoring:
- schema validity
- expected label/category where known
- KB relevance
- evidence grounding
- required section presence
- quote exactness
- determinism

## Phase 6 — Design note + README

Document:
- top 3 production failure modes
- detection and mitigation
- latency vs quality trade-off
- hard-latency changes
- PII/data sensitivity
- 10× scaling behavior

## Phase 7 — Bonus

Prioritize:
1. GitHub Actions eval CI
2. Prompt versioning
3. Streamlit UI

These are low-risk additions with strong demo value.

## 4-hour prioritization

**Hour 1:** dataset + skeleton + retrieval  
**Hour 2:** Task 1 + Task 2 MVP  
**Hour 3:** evaluation harness + deterministic checks  
**Hour 4:** README/design note + CI/UI/polish

If time becomes tight, skip fancy UI before skipping evaluation and evidence checks.
