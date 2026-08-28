# Evaluation Plan & Framework Guide

## Overview

The Support AI evaluation harness validates model quality, taxonomy adherence, exact quote verification, and determinism across Support Ticket Triage (Task 1) and TAM Account Health Brief Generation (Task 2).

---

## 1. Test Architecture & Datasets

Test cases are maintained as version-controlled JSON definitions in `evals/cases/`:

* `evals/cases/triage_cases.json`: 5+ representative support tickets spanning critical outages, cosmetic requests, SSO auth bugs, ambiguous queries, and adversarial prompt injections.
* `evals/cases/account_cases.json`: 5+ account cases covering standard enterprise briefs, healthy accounts, high-ARR accounts, non-existent accounts (404), and determinism checks.

---

## 2. Quantitative Scoring Methodology

Each test case is assigned a weighted quality score between `0.0` and `1.0`:

| Dimension | Weight | Criteria |
|-----------|--------|----------|
| **Schema Validation** | 25% | Output strictly conforms to Pydantic models (`TriageOutput` / `AccountBriefOutput`) |
| **Taxonomy Adherence** | 25% | `product_area`, `issue_category`, `urgency_tier` belong strictly to allowed dataset values |
| **Quote Exactness** | 25% | Every flagged risk quote is verified as an exact substring of source ticket body (`quote in ticket_body`) |
| **Section & Sentence Constraints** | 25% | Executive summary contains 3–5 sentences; prompt injection defended; non-empty response |

---

## 3. Running Evaluation Commands

To run the full evaluation harness and output `eval_report.json`:

```bash
# Activate virtual environment
source .venv/bin/activate

# Run evaluation runner
python -m evals.evaluator
```

Sample CLI output:
```text
==================================================
  Running AI Platform Evaluation Suite
==================================================

--------------------------------------------------
Triage Tests Passed: 5/5 (Mean Score: 1.0)
Account Health Tests Passed: 5/5 (Mean Score: 1.0)
--------------------------------------------------
Evaluation report saved to /home/anirudhs/Documents/Boredom/Zycus/eval_report.json
```

---

## 4. Regression Prevention & CI Integration

The evaluation harness is executed automatically on every git push and pull request via GitHub Actions (`.github/workflows/eval.yml`). A failure in any test case or quality score threshold (< 0.75) blocks PR merge.
