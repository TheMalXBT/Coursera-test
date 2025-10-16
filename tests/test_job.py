from __future__ import annotations

from typing import Iterable, List

from mention_monitor.content import ContentEngine
from mention_monitor.exceptions import RateLimitError
from mention_monitor.job import MentionMonitoringJob
from mention_monitor.storage import SinceIdStore


class FakeMentionClient:
    def __init__(self, mentions: Iterable[dict[str, object]]) -> None:
        self._mentions = list(mentions)
        self.calls: List[int | None] = []

    def fetch_mentions(self, since_id: int | None = None) -> list[dict[str, object]]:
        self.calls.append(since_id)
        return list(self._mentions)


class RecordingReplyClient:
    def __init__(self) -> None:
        self.sent: list[tuple[int, str]] = []

    def send_reply(self, mention: dict[str, object], body: str) -> None:
        self.sent.append((int(mention["id"]), body))


def base_generator(mention: dict[str, object]) -> str:
    handle = mention["user"]["handle"]
    return f"@{handle} appreciate the mention!"


def test_run_cycle_processes_mentions_and_updates_since_id(tmp_path) -> None:
    mentions = [
        {"id": 5, "user": {"handle": "alt"}, "text": "Hi"},
        {"id": 4, "user": {"handle": "alt"}, "text": "Earlier"},
    ]
    mention_client = FakeMentionClient(mentions)
    reply_client = RecordingReplyClient()
    store = SinceIdStore(tmp_path / "since.json")
    engine = ContentEngine(base_generator)
    job = MentionMonitoringJob(
        mention_client,
        reply_client,
        store,
        engine,
        rate_limit_backoff=0.0,
        sleep=lambda _: None,
    )

    processed = job.run_cycle("user-1")

    assert processed is True
    assert reply_client.sent == [
        (4, "@alt appreciate the mention!"),
        (5, "@alt appreciate the mention!"),
    ]
    assert store.get("user-1") == 5

    processed_again = job.run_cycle("user-1")
    assert processed_again is False
    assert reply_client.sent == [
        (4, "@alt appreciate the mention!"),
        (5, "@alt appreciate the mention!"),
    ]


def test_rate_limit_during_reply_defers_processing(tmp_path) -> None:
    mentions = [
        {"id": 10, "user": {"handle": "alt"}, "text": "hi"},
        {"id": 11, "user": {"handle": "alt"}, "text": "hi again"},
    ]
    mention_client = FakeMentionClient(mentions)

    class RateLimitedReplyClient:
        def __init__(self) -> None:
            self.calls = 0

        def send_reply(self, mention: dict[str, object], body: str) -> None:
            self.calls += 1
            raise RateLimitError("Too many requests", retry_after=0.25)

    reply_client = RateLimitedReplyClient()
    store = SinceIdStore(tmp_path / "since.json")
    engine = ContentEngine(base_generator)
    sleeps: list[float] = []
    job = MentionMonitoringJob(
        mention_client,
        reply_client,
        store,
        engine,
        rate_limit_backoff=1.0,
        sleep=sleeps.append,
    )

    processed = job.run_cycle("user-2")

    assert processed is False
    assert reply_client.calls == 1
    assert store.get("user-2") is None
    assert sleeps == [0.25]


def test_run_cycle_skips_duplicate_mentions(tmp_path) -> None:
    mentions = [
        {"id": 3, "user": {"handle": "alt"}, "text": "Hello"},
        {"id": 3, "user": {"handle": "alt"}, "text": "Hello"},
        {"id": 4, "user": {"handle": "alt"}, "text": "Hi"},
    ]
    mention_client = FakeMentionClient(mentions)
    reply_client = RecordingReplyClient()
    store = SinceIdStore(tmp_path / "since.json")
    engine = ContentEngine(base_generator)
    job = MentionMonitoringJob(
        mention_client,
        reply_client,
        store,
        engine,
        rate_limit_backoff=0.0,
        sleep=lambda _: None,
    )

    job.run_cycle("user-3")

    assert reply_client.sent == [
        (3, "@alt appreciate the mention!"),
        (4, "@alt appreciate the mention!"),
    ]
    assert store.get("user-3") == 4
