import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from app.config import settings


class AccountRepository:

    def __init__(self, file_path: Optional[Path] = None):
        self.file_path = file_path or (settings.data_dir / "accounts.json")
        self._accounts: List[Dict[str, Any]] = []
        self._account_map: Dict[str, Dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.file_path.exists():
            self._accounts = []
            self._account_map = {}
            return

        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self._accounts = data if isinstance(data, list) else []

        self._account_map = {
            a["account_id"]: a for a in self._accounts if "account_id" in a
        }

    def get_all(self) -> List[Dict[str, Any]]:
        return list(self._accounts)

    def get_account(self, account_id: str) -> Optional[Dict[str, Any]]:
        return self._account_map.get(account_id)
