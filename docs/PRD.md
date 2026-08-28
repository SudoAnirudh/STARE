# Product Requirements Document — Support AI Copilot

## 1. Product summary

Build an internal AI copilot for Technical Support and Technical Account Management teams. It reduces manual triage and QBR preparation by turning support tickets, account summaries, and the supplied product knowledge base into structured, evidence-backed outputs.

## 2. Problem

Support engineers need consistent classification, routing, prioritisation, and first-response drafts. TAMs currently spend 30+ minutes assembling account context before QBRs.

## 3. Goals

### Ticket triage
- Accept a raw ticket as text or `{subject, body}` JSON.
- Classify product area, issue category, and urgency P1–P4.
- Explain the classification.
- Match known issue patterns and surface relevant KB documentation.
- Recommend responder team.
- Draft a first response.

### TAM health
- Accept an account ID.
- Pull the account summary and last 90 days of tickets.
- Produce:
  1. Executive summary of 3–5 sentences
  2. Open risks & flagged issues
  3. Recommended TAM talking points
- Flag churn/escalation signals and provide a direct ticket quote for every flag.
- Produce deterministic output for identical input.

### Evaluation
- At least five tests per task.
- At least one adversarial case per task.
- Pass/fail plus 0–1 quality score per case.
- JSON or Markdown summary report.

## 4. Non-goals

- Autonomous customer communication.
- External web search.
- Production customer data.
- Automatic ticket closure.
- Automatic account-risk decisions without evidence.

## 5. Users

- Tier-1 support engineers
- Tier-2 support engineers
- Technical Account Managers
- Internal AI/product engineering team

## 6. Success criteria

- Valid structured output on normal and adversarial inputs.
- Every risk flag has source evidence.
- KB matches are traceable to supplied documents.
- Same input produces the same Task 2 result.
- Evaluation report is reproducible from a clean environment.
- No secrets are committed.

## 7. UX

Primary UX can be API-first. Optional Streamlit demo should expose:
- Ticket input → triage result
- Account ID → health brief
- Evaluation dashboard → pass rate and quality score
