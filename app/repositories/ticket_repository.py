import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from app.config import settings


class TicketRepository:

    def __init__(self, file_path: Optional[Path] = None):
        self.file_path = file_path or (settings.data_dir / "tickets.json")
        self._tickets: List[Dict[str, Any]] = []
        self._ticket_map: Dict[str, Dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.file_path.exists():
            self._tickets = []
            self._ticket_map = {}
            return

        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self._tickets = data if isinstance(data, list) else []

        self._ticket_map = {
            t["ticket_id"]: t for t in self._tickets if "ticket_id" in t
        }

    def get_all(self) -> List[Dict[str, Any]]:
        return list(self._tickets)

    def get_ticket(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        return self._ticket_map.get(ticket_id)

    def get_tickets_for_account(self, account_id: str) -> List[Dict[str, Any]]:
        return [t for t in self._tickets if t.get("account_id") == account_id]

    def get_recent_tickets(
        self,
        account_id: str,
        days: int = 90,
        reference_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        account_tickets = self.get_tickets_for_account(account_id)
        if not account_tickets:
            return []

        # If reference_date is not provided, use the maximum ticket creation date across the account/dataset
        if reference_date is None:
            max_dt = None
            for t in account_tickets:
                dt = self._parse_iso_date(t.get("created_at", ""))
                if dt and (max_dt is None or dt > max_dt):
                    max_dt = dt
            reference_date = max_dt or datetime.now(timezone.utc)

        cutoff = reference_date - timedelta(days=days)

        recent = []
        for t in account_tickets:
            dt = self._parse_iso_date(t.get("created_at", ""))
            if dt and dt >= cutoff:
                recent.append(t)

        # Sort deterministically by created_at, then ticket_id
        recent.sort(
            key=lambda x: (
                x.get("created_at", ""),
                x.get("ticket_id", ""),
            )
        )
        return recent

    @staticmethod
    def _parse_iso_date(date_str: str) -> Optional[datetime]:
        if not date_str:
            return None
        try:
            clean_str = date_str.replace("Z", "+00:00")
            dt = datetime.fromisoformat(clean_str)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, TypeError):
            return None
