# Prompt Changelog

## triage_v1.0
Initial production-oriented triage prompt:
- strict JSON
- KB-only grounding
- explicit uncertainty
- no unsupported actions

## account_health_v1.0
Initial account-health prompt:
- exactly three sections
- evidence requirement for every risk
- direct quote requirement
- no unsupported facts

## Versioning rule

Any change to wording, output schema, evidence rules, or model behavior that can affect evaluation should increment the prompt version and add a changelog entry.
