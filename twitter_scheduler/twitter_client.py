from __future__ import annotations

import random
import time
from typing import Optional

import tweepy
from tweepy.errors import TweepyException

from .config import RetryConfig, TwitterAuthConfig
from .logging_setup import get_logger


class TwitterAPIError(RuntimeError):
    """Raised when the Twitter API call ultimately fails."""


class TwitterAPIClient:
    """Lightweight wrapper around Tweepy for posting tweets with retries."""

    def __init__(self, auth_config: TwitterAuthConfig, retry_config: RetryConfig) -> None:
        self._retry = retry_config
        self._logger = get_logger(self.__class__.__name__)
        self._api = self._build_api(auth_config)

    @staticmethod
    def _build_api(auth_config: TwitterAuthConfig) -> tweepy.API:
        auth_handler = tweepy.OAuth1UserHandler(
            auth_config.api_key,
            auth_config.api_key_secret,
            auth_config.access_token,
            auth_config.access_token_secret,
        )

        api = tweepy.API(auth_handler, wait_on_rate_limit=True)
        return api

    def post_tweet(self, text: str) -> Optional[tweepy.Status]:
        """Attempt to post a tweet with retry and backoff logic."""

        attempt = 0
        backoff = self._retry.initial_backoff_seconds
        while attempt < self._retry.max_attempts:
            attempt += 1
            try:
                self._logger.info("Attempting to publish tweet (attempt %s/%s)", attempt, self._retry.max_attempts)
                result = self._api.update_status(status=text)
                tweet_id = getattr(result, "id", None)
                self._logger.info("Successfully published tweet id=%s", tweet_id)
                return result
            except TweepyException as exc:  # pragma: no cover - network call
                self._logger.warning("Twitter API error on attempt %s: %s", attempt, exc, exc_info=True)
                if attempt >= self._retry.max_attempts:
                    raise TwitterAPIError("Exhausted retry attempts when posting tweet") from exc

                jitter = random.uniform(0, self._retry.jitter_seconds)
                sleep_for = min(backoff + jitter, self._retry.max_backoff_seconds)
                self._logger.info("Retrying tweet in %.2f seconds", sleep_for)
                time.sleep(sleep_for)
                backoff = min(backoff * self._retry.backoff_multiplier, self._retry.max_backoff_seconds)
        return None
