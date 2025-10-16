from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import time, tzinfo
from pathlib import Path
from typing import Optional

import pytz
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"


@dataclass(frozen=True)
class TwitterAuthConfig:
    api_key: str
    api_key_secret: str
    access_token: str
    access_token_secret: str
    bearer_token: Optional[str]


@dataclass(frozen=True)
class RetryConfig:
    max_attempts: int
    initial_backoff_seconds: float
    backoff_multiplier: float
    max_backoff_seconds: float
    jitter_seconds: float


@dataclass(frozen=True)
class SchedulerWindow:
    start: time
    end: time


@dataclass(frozen=True)
class SchedulerConfig:
    timezone: tzinfo
    min_posts_per_day: int
    max_posts_per_day: int
    window: SchedulerWindow
    refresh_hour_utc: int


@dataclass(frozen=True)
class LoggingConfig:
    log_file: Path


@dataclass(frozen=True)
class StorageConfig:
    posted_history_file: Path


@dataclass(frozen=True)
class ContentConfig:
    posts_source_file: Path


@dataclass(frozen=True)
class AppConfig:
    twitter_auth: TwitterAuthConfig
    retry: RetryConfig
    scheduler: SchedulerConfig
    logging: LoggingConfig
    storage: StorageConfig
    content: ContentConfig


def _env(key: str, default: Optional[str] = None) -> Optional[str]:
    value = os.getenv(key, default)
    if value is not None and isinstance(default, str):
        return value
    return value


def _parse_int(name: str, default: int, minimum: Optional[int] = None, maximum: Optional[int] = None) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        value = default
    else:
        try:
            value = int(raw_value)
        except ValueError as exc:  # pragma: no cover - sanity guard
            raise ValueError(f"Environment variable {name} must be an integer") from exc

    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} must be <= {maximum}")
    return value


def _parse_float(name: str, default: float, minimum: Optional[float] = None, maximum: Optional[float] = None) -> float:
    raw_value = os.getenv(name)
    if raw_value is None:
        value = default
    else:
        try:
            value = float(raw_value)
        except ValueError as exc:  # pragma: no cover - sanity guard
            raise ValueError(f"Environment variable {name} must be numeric") from exc

    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be >= {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} must be <= {maximum}")
    return value


def _parse_time(name: str, default: str) -> time:
    raw_value = os.getenv(name, default)
    parts = raw_value.split(":")
    if len(parts) != 2:
        raise ValueError(f"{name} must be in HH:MM format")
    hour, minute = parts
    try:
        hour_value = int(hour)
        minute_value = int(minute)
    except ValueError as exc:  # pragma: no cover - sanity guard
        raise ValueError(f"{name} must be numerical HH:MM") from exc
    if not 0 <= hour_value <= 23:
        raise ValueError(f"{name} hour must be between 0 and 23")
    if not 0 <= minute_value <= 59:
        raise ValueError(f"{name} minute must be between 0 and 59")
    return time(hour=hour_value, minute=minute_value)


def load_config() -> AppConfig:
    api_key = _env("TWITTER_API_KEY")
    api_secret = _env("TWITTER_API_SECRET")
    access_token = _env("TWITTER_ACCESS_TOKEN")
    access_secret = _env("TWITTER_ACCESS_SECRET")
    bearer_token = _env("TWITTER_BEARER_TOKEN")

    if not all([api_key, api_secret, access_token, access_secret]):
        raise EnvironmentError(
            "Twitter API credentials (TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, "
            "TWITTER_ACCESS_SECRET) must be provided."
        )

    timezone_name = os.getenv("TWITTER_TIMEZONE", "UTC")
    try:
        timezone_value = pytz.timezone(timezone_name)
    except pytz.UnknownTimeZoneError as exc:  # pragma: no cover - simple validation guard
        raise ValueError(f"Unknown timezone: {timezone_name}") from exc

    window_start = _parse_time("TWITTER_POST_WINDOW_START", "09:00")
    window_end = _parse_time("TWITTER_POST_WINDOW_END", "17:00")
    if window_start >= window_end:
        raise ValueError("TWITTER_POST_WINDOW_START must be earlier than TWITTER_POST_WINDOW_END")

    min_posts = _parse_int("TWITTER_MIN_POSTS_PER_DAY", 1, minimum=0, maximum=10)
    max_posts = _parse_int("TWITTER_MAX_POSTS_PER_DAY", 5, minimum=min_posts, maximum=20)

    refresh_hour = _parse_int("TWITTER_SCHEDULE_REFRESH_HOUR_UTC", 0, minimum=0, maximum=23)

    retry_attempts = _parse_int("TWITTER_MAX_RETRIES", 3, minimum=1, maximum=10)
    initial_backoff = _parse_float("TWITTER_INITIAL_BACKOFF_SECONDS", 5.0, minimum=0.1)
    multiplier = _parse_float("TWITTER_BACKOFF_MULTIPLIER", 2.0, minimum=1.0)
    max_backoff = _parse_float("TWITTER_MAX_BACKOFF_SECONDS", 60.0, minimum=initial_backoff)
    jitter_seconds = _parse_float("TWITTER_BACKOFF_JITTER_SECONDS", 1.0, minimum=0.0, maximum=30.0)

    logs_dir = os.getenv("TWITTER_LOG_DIR")
    log_file_env = os.getenv("TWITTER_LOG_FILE")
    if log_file_env:
        log_file = Path(log_file_env)
    else:
        root_dir = Path(logs_dir) if logs_dir else LOGS_DIR
        log_file = root_dir / "twitter_scheduler.log"

    storage_path_env = os.getenv("TWITTER_POSTED_HISTORY_FILE")
    if storage_path_env:
        posted_history_file = Path(storage_path_env)
    else:
        posted_history_file = DATA_DIR / "posted_posts.json"

    posts_source_env = os.getenv("TWITTER_POSTS_SOURCE_FILE")
    if posts_source_env:
        posts_source_file = Path(posts_source_env)
    else:
        posts_source_file = BASE_DIR / "posts.json"

    twitter_auth = TwitterAuthConfig(
        api_key=api_key,
        api_key_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_secret,
        bearer_token=bearer_token,
    )

    retry_config = RetryConfig(
        max_attempts=retry_attempts,
        initial_backoff_seconds=initial_backoff,
        backoff_multiplier=multiplier,
        max_backoff_seconds=max_backoff,
        jitter_seconds=jitter_seconds,
    )

    scheduler_config = SchedulerConfig(
        timezone=timezone_value,
        min_posts_per_day=min_posts,
        max_posts_per_day=max_posts,
        window=SchedulerWindow(start=window_start, end=window_end),
        refresh_hour_utc=refresh_hour,
    )

    logging_config = LoggingConfig(log_file=log_file)
    storage_config = StorageConfig(posted_history_file=posted_history_file)
    content_config = ContentConfig(posts_source_file=posts_source_file)

    return AppConfig(
        twitter_auth=twitter_auth,
        retry=retry_config,
        scheduler=scheduler_config,
        logging=logging_config,
        storage=storage_config,
        content=content_config,
    )
