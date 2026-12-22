"""Simple persistent JSON history store for PolyGen."""
from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List

HISTORY_FILE = Path(__file__).parent / "history_store.json"


class HistoryStore:
    def __init__(self, path: Path = HISTORY_FILE):
        self.path = path
        self.items: List[Dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                self.items = json.loads(self.path.read_text(encoding="utf-8"))
            except Exception:
                self.items = []

    def _save(self) -> None:
        try:
            self.path.write_text(json.dumps(self.items[:100], indent=2), encoding="utf-8")
        except Exception:
            pass

    def add(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        record = {
            "id": str(uuid.uuid4())[:8],
            "timestamp": time.strftime("%H:%M:%S"),
            **entry,
        }
        self.items.insert(0, record)
        self.items = self.items[:100]
        self._save()
        return record

    def list(self, limit: int = 40) -> List[Dict[str, Any]]:
        return self.items[:limit]

    def clear(self) -> None:
        self.items = []
        self._save()
