"""Application configuration management for the Alt Timeline Bot."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, Optional, TypeVar

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is declared but keep graceful fallback
    load_dotenv = None  # type: ignore[assignment]

if load_dotenv is not None:  # pragma: no cover - simple side-effect
    load_dotenv(override=False)


class ConfigError(Exception):
    """Raised when configuration cannot be loaded safely."""


@dataclass(frozen=True)
class TwitterAuthConfig:
    """Credentials required to authenticate against the Twitter API."""

    api_key: str
    api_secret: str
    access_token: str
    access_secret: str


@dataclass(frozen=True)
class PostingConfig:
    """Settings that control posting cadence for the bot."""

    daily_limit: int
    per_run_limit: int


@dataclass(frozen=True)
class LoggingConfig:
    """Logging preferences for the application."""

    level: str
    format: str


@dataclass(frozen=True)
class AppConfig:
    """Aggregate configuration for the Alt Timeline Bot."""

    twitter: TwitterAuthConfig
    posting: PostingConfig
    logging: LoggingConfig


T = TypeVar("T")


def _parse_env(
    key: str,
    parser: Callable[[str], T],
    *,
    default: Optional[T] = None,
    required: bool = False,
) -> Optional[T]:
    """Retrieve and parse an environment variable."""

    raw_value = os.getenv(key)
    if raw_value is None:
        if required and default is None:
            raise ConfigError(f"Missing required environment variable: {key}")
        return default

    if raw_value.strip() == "":
        if required and default is None:
            raise ConfigError(f"Environment variable {key} cannot be empty.")
        return default

    try:
        return parser(raw_value)
    except ValueError as exc:  # pragma: no cover - defensive programming against bad input
        raise ConfigError(
            f"Environment variable {key} is invalid: {exc}."
        ) from exc


def _get_env(key: str, *, default: Optional[str] = None, required: bool = False) -> Optional[str]:
    """Fetch a string environment variable."""

    return _parse_env(key, lambda value: value, default=default, required=required)


def _get_int_env(key: str, *, default: Optional[int] = None, required: bool = False) -> int:
    """Fetch an integer environment variable."""

    value = _parse_env(key, int, default=default, required=required)
    if value is None:
        raise ConfigError(f"Missing required environment variable: {key}")
    return value


@lru_cache(maxsize=1)
def load_config() -> AppConfig:
    """Load and cache the application configuration from the environment."""

    twitter = TwitterAuthConfig(
        api_key=_get_env("TWITTER_API_KEY", required=True),
        api_secret=_get_env("TWITTER_API_SECRET", required=True),
        access_token=_get_env("TWITTER_ACCESS_TOKEN", required=True),
        access_secret=_get_env("TWITTER_ACCESS_SECRET", required=True),
    )

    posting = PostingConfig(
        daily_limit=_get_int_env("POST_LIMIT_DAILY", default=10),
        per_run_limit=_get_int_env("POST_LIMIT_PER_RUN", default=3),
    )

    logging = LoggingConfig(
        level=_get_env("LOG_LEVEL", default="INFO") or "INFO",
        format=_get_env(
            "LOG_FORMAT",
            default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )
        or "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    return AppConfig(twitter=twitter, posting=posting, logging=logging)


__all__ = [
    "AppConfig",
    "ConfigError",
    "LoggingConfig",
    "PostingConfig",
    "TwitterAuthConfig",
    "load_config",
]
