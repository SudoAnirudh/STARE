# Prompt Changelog

## triage_v1
Initial ticket triage system & user prompt templates:
- Closed-set label constraint (`urgency_tier ∈ {P1, P2, P3, P4}`)
- `<ticket>` and `<knowledge_base_evidence>` delimiters for prompt injection defense
- Strict JSON output matching `TriageOutput` Pydantic schema

## account_brief_v1
Initial TAM account health brief system & user prompt templates:
- Enforces exactly 3 sections: `executive_summary` (3-5 sentences), `open_risks_and_flagged_issues`, and `recommended_talking_points`
- Direct exact substring quote requirement for every flagged risk
- `<account_summary>` and `<tickets_90_days>` delimitation

## evidence_checker_v1
Initial evidence validation checker prompt:
- Rejects unverifiable or modified quotes against ticket text
