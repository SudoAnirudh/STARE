# API Contract

## POST /triage

### Request

```json
{
  "subject": "Example issue",
  "body": "Customer description..."
}
```

### Response fields

- `product_area`
- `issue_category`
- `urgency`
- `reasoning`
- `known_issue_match`
- `kb_matches`
- `recommended_team`
- `draft_response`

## GET /accounts/{account_id}/health

### Response fields

- `account_id`
- `executive_summary`
- `open_risks`
- `talking_points`

Each `open_risks[]` item should include:
- risk
- severity
- ticket_id
- direct_quote

## POST /evaluate

Runs the configured evaluation suite and returns the summary plus per-test scores.
