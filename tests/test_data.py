from app.repositories.account_repository import AccountRepository
from app.repositories.ticket_repository import TicketRepository


def test_ticket_repository_loading():
    repo = TicketRepository()
    tickets = repo.get_all()
    assert len(tickets) == 500, f"Expected 500 tickets, got {len(tickets)}"
    ticket = repo.get_ticket("TKT-10042")
    assert ticket is not None
    assert ticket["account_id"] == "ACC-8172"


def test_account_repository_loading():
    repo = AccountRepository()
    accounts = repo.get_all()
    assert len(accounts) == 50, f"Expected 50 accounts, got {len(accounts)}"
    account = repo.get_account("ACC-3336")
    assert account is not None
    assert account["company"] == "Omni Consumer Products"


def test_recent_tickets_filtering():
    repo = TicketRepository()
    recent = repo.get_recent_tickets("ACC-3336", days=90)
    assert isinstance(recent, list)
    for i in range(len(recent) - 1):
        t1_created = recent[i].get("created_at", "")
        t2_created = recent[i + 1].get("created_at", "")
        assert t1_created <= t2_created
