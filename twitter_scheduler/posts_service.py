from __future__ import annotations

import json
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Deque, Dict, List, Optional

from .logging_setup import get_logger


@dataclass
class PostCandidate:
    text: str
    metadata: Dict[str, str] = field(default_factory=dict)


class FileBackedPostProvider:
    """Loads post candidates from a user-provided file."""

    def __init__(self, source_file: Path) -> None:
        self._source_file = source_file
        self._queue: Deque[PostCandidate] = deque()
        self._logger = get_logger(self.__class__.__name__)
        self.refresh()

    def refresh(self) -> None:
        posts = self._load_posts()
        self._queue = deque(posts)
        self._logger.info(
            "Loaded %s post candidates from %s", len(self._queue), self._source_file
        )

    def get_next_post(self) -> Optional[PostCandidate]:
        if not self._queue:
            self.refresh()
        if not self._queue:
            self._logger.warning("No posts available for publishing")
            return None
        candidate = self._queue.popleft()
        self._logger.debug("Dequeued post candidate: %s", candidate)
        return candidate

    def _load_posts(self) -> List[PostCandidate]:
        if not self._source_file.exists():
            self._logger.warning("Post source file %s not found", self._source_file)
            return []

        if self._source_file.suffix.lower() == ".json":
            return self._load_json_posts()
        return self._load_plaintext_posts()

    def _load_json_posts(self) -> List[PostCandidate]:
        try:
            raw_payload = json.loads(self._source_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            self._logger.error("Failed to parse JSON posts file %s: %s", self._source_file, exc)
            return []

        posts: List[PostCandidate] = []
        if isinstance(raw_payload, list):
            for entry in raw_payload:
                if isinstance(entry, str):
                    posts.append(PostCandidate(text=entry))
                elif isinstance(entry, dict) and "text" in entry:
                    metadata = {
                        key: str(value)
                        for key, value in entry.items()
                        if key != "text"
                    }
                    posts.append(PostCandidate(text=str(entry["text"]), metadata=metadata))
                else:
                    self._logger.debug("Skipping unsupported entry in posts file: %s", entry)
        else:
            self._logger.error("JSON posts file must contain a list of strings or objects")

        return posts

    def _load_plaintext_posts(self) -> List[PostCandidate]:
        content = self._source_file.read_text(encoding="utf-8")
        posts = [PostCandidate(text=line.strip()) for line in content.splitlines() if line.strip()]
        return posts
