from __future__ import annotations

import logging
import time
from typing import Callable, Iterable, Mapping, Sequence

from .content import ContentEngine
from .exceptions import RateLimitError
from .storage import SinceIdStore

Mention = Mapping[str, object]


class MentionMonitoringJob:
    def __init__(
        self,
        mention_client: object,
        reply_client: object,
        store: SinceIdStore,
        content_engine: ContentEngine,
        poll_interval: float = 60.0,
        rate_limit_backoff: float = 5.0,
        logger: logging.Logger | None = None,
        sleep: Callable[[float], None] | None = None,
    ) -> None:
        self._mention_client = mention_client
        self._reply_client = reply_client
        self._store = store
        self._content_engine = content_engine
        self._poll_interval = poll_interval
        self._rate_limit_backoff = rate_limit_backoff
        self._logger = logger or logging.getLogger(__name__)
        self._sleep = sleep or time.sleep

    def run(self, user_id: str, should_stop: Callable[[], bool] | None = None) -> None:
        while True:
            if should_stop and should_stop():
                break
            self.run_cycle(user_id)
            if should_stop and should_stop():
                break
            self._sleep(self._poll_interval)

    def run_cycle(self, user_id: str) -> bool:
        since_id = self._store.get(user_id)
        try:
            mentions = self._fetch_mentions(since_id)
        except RateLimitError as exc:
            self._handle_rate_limit("mention polling", exc)
            return False

        highest_processed: int | None = since_id
        processed_ids: set[int] = set()
        replies_sent = 0

        for mention in self._ordered_mentions(mentions):
            mention_id = self._extract_id(mention)
            if mention_id in processed_ids:
                continue
            processed_ids.add(mention_id)
            if since_id is not None and mention_id <= since_id:
                continue

            try:
                reply_body = self._content_engine.generate_reply(user_id, mention)
            except (TypeError, ValueError) as exc:
                self._logger.warning("Skipping mention %s: %s", mention_id, exc)
                continue

            if not reply_body:
                self._logger.debug("Skipping mention %s due to empty reply", mention_id)
                continue

            try:
                self._reply_client.send_reply(mention, reply_body)
            except RateLimitError as exc:
                processed_ids.remove(mention_id)
                self._handle_rate_limit("reply publishing", exc, mention_id)
                break
            except Exception:  # pragma: no cover - defensive logging
                self._logger.exception("Failed to publish reply for mention %s", mention_id)
                break

            replies_sent += 1
            highest_processed = self._update_highest(highest_processed, mention_id)
            self._logger.info("Replied to mention %s", mention_id)
        else:
            if highest_processed is not None and highest_processed != since_id:
                self._store.set(user_id, highest_processed)
            return replies_sent > 0

        if replies_sent and highest_processed is not None and highest_processed != since_id:
            self._store.set(user_id, highest_processed)
        return False

    def _fetch_mentions(self, since_id: int | None) -> Sequence[Mention]:
        return self._mention_client.fetch_mentions(since_id=since_id)

    def _ordered_mentions(self, mentions: Iterable[Mention]) -> list[Mention]:
        return sorted(list(mentions), key=lambda item: self._extract_id(item))

    def _extract_id(self, mention: Mention) -> int:
        candidate = mention.get("id")
        if isinstance(candidate, int):
            return candidate
        if isinstance(candidate, str) and candidate.isdigit():
            return int(candidate)
        raise ValueError("Mention payload must include an integer 'id'")

    def _update_highest(self, highest: int | None, candidate: int) -> int:
        if highest is None:
            return candidate
        return max(highest, candidate)

    def _handle_rate_limit(self, context: str, exc: RateLimitError, mention_id: int | None = None) -> None:
        wait_time = exc.retry_after if exc.retry_after and exc.retry_after > 0 else self._rate_limit_backoff
        if mention_id is None:
            self._logger.warning("Rate limit encountered during %s: %s", context, exc)
        else:
            self._logger.warning(
                "Rate limit encountered during %s for mention %s: %s", context, mention_id, exc
            )
        self._sleep(wait_time)
