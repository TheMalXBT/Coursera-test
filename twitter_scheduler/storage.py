from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Dict, Optional

from .logging_setup import get_logger


@dataclass
class PostedRecord:
    hash_value: str
    text: str
    created_at: datetime

    def to_dict(self) -> Dict[str, str]:
        return {
            "hash": self.hash_value,
            "text": self.text,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, str]) -> "PostedRecord":
        return cls(
            hash_value=payload["hash"],
            text=payload.get("text", ""),
            created_at=datetime.fromisoformat(payload["created_at"]),
        )


class PostedContentStore:
    """Simple persistent store to track posted tweet bodies.

    Helps defend against accidental duplicate posts by keeping a rolling
    history of recently published tweet payloads and comparing new candidates.
    """

    def __init__(self, storage_file: Path) -> None:
        self._storage_file = storage_file
        self._lock = threading.RLock()
        self._records: Dict[str, PostedRecord] = {}
        self._logger = get_logger(self.__class__.__name__)
        self._load()

    def _load(self) -> None:
        with self._lock:
            if not self._storage_file.exists():
                self._storage_file.parent.mkdir(parents=True, exist_ok=True)
                self._storage_file.write_text("[]", encoding="utf-8")
                self._records = {}
                return

            try:
                raw_data = json.loads(self._storage_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self._logger.warning(
                    "Storage file %s was corrupt; resetting posted tweet history.",
                    self._storage_file,
                )
                self._storage_file.write_text("[]", encoding="utf-8")
                raw_data = []

            self._records = {}
            for entry in raw_data:
                try:
                    record = PostedRecord.from_dict(entry)
                except (KeyError, ValueError):
                    self._logger.debug("Skipping malformed posted record: %s", entry)
                    continue
                self._records[record.hash_value] = record

    def _hash(self, text: str) -> str:
        normalized = " ".join(text.strip().split())
        return sha256(normalized.encode("utf-8")).hexdigest()

    def has_been_posted(self, text: str) -> bool:
        digest = self._hash(text)
        with self._lock:
            return digest in self._records

    def mark_posted(self, text: str) -> None:
        digest = self._hash(text)
        record = PostedRecord(hash_value=digest, text=text, created_at=datetime.now(timezone.utc))
        with self._lock:
            self._records[digest] = record
            serialized = [item.to_dict() for item in self._records.values()]
            self._storage_file.write_text(json.dumps(serialized, indent=2), encoding="utf-8")
        self._logger.debug("Recorded posted tweet hash=%s", digest)
