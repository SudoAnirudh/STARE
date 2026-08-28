from app.schemas.triage import TriageInput
from app.services.account_service import AccountService
from app.services.triage_service import TriageService


def test_triage_determinism():
    service = TriageService()
    inp = TriageInput(
        subject="Unable to connect DataBridge Pro to Connectors",
        body="Our Connectors pipeline has been failing since yesterday morning. Error message: ERR_CONNECTION_TIMEOUT after 30s.",
    )
    res1 = service.triage_ticket(inp)
    res2 = service.triage_ticket(inp)

    assert res1.product_area == res2.product_area
    assert res1.issue_category == res2.issue_category
    assert res1.urgency_tier == res2.urgency_tier
    assert res1.known_issue_match == res2.known_issue_match
    assert res1.recommended_responder_team == res2.recommended_responder_team


def test_account_brief_determinism():
    service = AccountService()
    brief1 = service.generate_account_brief("ACC-3336")
    brief2 = service.generate_account_brief("ACC-3336")

    assert brief1.account_id == brief2.account_id
    assert brief1.executive_summary == brief2.executive_summary
    assert len(brief1.open_risks_and_flagged_issues) == len(
        brief2.open_risks_and_flagged_issues
    )
    assert brief1.recommended_talking_points == brief2.recommended_talking_points
