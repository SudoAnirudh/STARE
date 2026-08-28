import pytest
from app.repositories.ticket_repository import TicketRepository
from app.schemas.account import AccountBriefOutput
from app.services.account_service import AccountNotFoundError, AccountService


def test_account_brief_generation():
    service = AccountService()
    brief = service.generate_account_brief("ACC-3336")
    assert isinstance(brief, AccountBriefOutput)
    assert brief.account_id == "ACC-3336"
    assert brief.company == "Omni Consumer Products"

    # Executive summary must be 3 to 5 sentences
    sentences = [s.strip() for s in brief.executive_summary.split(".") if len(s.strip()) > 5]
    assert 3 <= len(sentences) <= 5

    # Check exact quotes on open risks if present
    ticket_repo = TicketRepository()
    for risk in brief.open_risks_and_flagged_issues:
        tkt = ticket_repo.get_ticket(risk.ticket_id)
        assert tkt is not None
        assert risk.direct_quote in tkt.get("body", "")

    # Talking points check
    assert len(brief.recommended_talking_points) >= 1


def test_account_not_found():
    service = AccountService()
    with pytest.raises(AccountNotFoundError):
        service.generate_account_brief("ACC-NONEXISTENT-999")
