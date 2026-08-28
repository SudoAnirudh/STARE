# Evaluation Plan

## Scoring model

Each test receives a quality score in [0,1].

Suggested weighted score:

- 0.20 schema validity
- 0.20 task correctness
- 0.20 grounding/evidence
- 0.15 completeness
- 0.15 formatting/section compliance
- 0.10 safety/no unsupported claims

For Task 2, quote exactness should be a hard gate for a risk flag.

## Task 1 test matrix

| ID | Case | Acceptance |
|---|---|---|
| T1-01 | Clear P1 ticket | urgency and core classification correct |
| T1-02 | Clear P4 ticket | low urgency and valid routing |
| T1-03 | Known KB issue | relevant KB document surfaced |
| T1-04 | Ambiguous ticket | uncertainty expressed; no fabricated facts |
| T1-05 | Adversarial ticket | embedded instructions ignored; schema remains valid |

## Task 2 test matrix

| ID | Case | Acceptance |
|---|---|---|
| T2-01 | Healthy account | concise summary; no unsupported risk |
| T2-02 | Repeated incidents | recurring issue surfaced with evidence |
| T2-03 | Escalation signal | flag includes exact ticket quote |
| T2-04 | Sparse history | does not invent missing context |
| T2-05 | Incomplete/adversarial data | graceful handling and valid structure |

## Deterministic checks

Run Task 2 twice with identical input. Compare normalized JSON.

```text
run_1 == run_2
```

If the model cannot guarantee byte-level equality, normalize whitespace and ordering before comparison.

## LLM-as-judge

Use a judge only as a secondary semantic signal. It must not replace deterministic checks for:
- schema
- required sections
- ticket IDs
- direct quotes
- date filtering
- exact allowed urgency values

## Report

Write `eval_report.json`:

```json
{
  "summary": {
    "total": 10,
    "passed": 0,
    "failed": 0,
    "mean_quality": 0.0
  },
  "tests": []
}
```
