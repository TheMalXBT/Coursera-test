from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import Dict, Optional


class SinceIdStore:
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        if not self._path.exists():
            self._write({})

    def get(self, user_id: str) -> Optional[int]:
        key = self._coerce_key(user_id)
        with self._lock:
            data = self._read()
            value = data.get(key)
            return int(value) if value is not None else None

    def set(self, user_id: str, since_id: Optional[int]) -> None:
        key = self._coerce_key(user_id)
        with self._lock:
            data = self._read()
            if since_id is None:
                data.pop(key, None)
            else:
                data[key] = int(since_id)
            self._write(data)

    def _coerce_key(self, user_id: str) -> str:
        return str(user_id)

    def _read(self) -> Dict[str, int]:
        if not self._path.exists():
            return {}
        with self._path.open("r", encoding="utf-8") as handle:
            try:
                payload = json.load(handle)
            except json.JSONDecodeError:
                return {}
        cleaned: Dict[str, int] = {}
        for key, value in payload.items():
            try:
                cleaned[key] = int(value)
            except (TypeError, ValueError):
                continue
        return cleaned

    def _write(self, data: Dict[str, int]) -> None:
        tmp_path = self._path.with_suffix(".tmp")
        with tmp_path.open("w", encoding="utf-8") as handle:
            json.dump(data, handle)
        tmp_path.replace(self._path)
