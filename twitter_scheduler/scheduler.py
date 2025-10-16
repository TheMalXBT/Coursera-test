from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from typing import List

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.date import DateTrigger

from .config import AppConfig
from .logging_setup import get_logger
from .posts_service import FileBackedPostProvider, PostCandidate
from .storage import PostedContentStore
from .twitter_client import TwitterAPIClient, TwitterAPIError


class SchedulerApp:
    """Coordinates daily scheduling of Twitter posts."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._logger = get_logger(self.__class__.__name__)
        self._scheduler = BackgroundScheduler(timezone=config.scheduler.timezone)
        self._post_provider = FileBackedPostProvider(config.content.posts_source_file)
        self._store = PostedContentStore(config.storage.posted_history_file)
        self._twitter_client = TwitterAPIClient(config.twitter_auth, config.retry)

    def start(self) -> None:
        self._logger.info("Starting Twitter post scheduler")
        self._schedule_daily_refresh()
        today = datetime.now(self._config.scheduler.timezone).date()
        self._schedule_posts_for_day(today)
        self._scheduler.start()
        self._logger.info("Scheduler started and running")

    def shutdown(self) -> None:
        self._logger.info("Shutting down scheduler")
        self._scheduler.shutdown(wait=False)

    def _schedule_daily_refresh(self) -> None:
        trigger = CronTrigger(hour=self._config.scheduler.refresh_hour_utc, minute=0, timezone="UTC")
        self._scheduler.add_job(self._refresh_schedule, trigger=trigger, id="daily-refresh", replace_existing=True)
        self._logger.debug(
            "Scheduled daily refresh at %02d:00 UTC", self._config.scheduler.refresh_hour_utc
        )

    def _refresh_schedule(self) -> None:
        tz = self._config.scheduler.timezone
        current_date = datetime.now(tz).date()
        self._logger.info("Refreshing schedule for %s", current_date)
        self._post_provider.refresh()
        self._schedule_posts_for_day(current_date)

    def _schedule_posts_for_day(self, target_date: date) -> None:
        run_times = self._generate_post_times(target_date)
        prefix = f"post-{target_date.isoformat()}-"

        # Remove previously scheduled jobs for the same day to avoid duplicates
        for job in list(self._scheduler.get_jobs()):
            if job.id.startswith(prefix):
                job.remove()

        for index, run_time in enumerate(run_times, start=1):
            trigger = DateTrigger(run_date=run_time)
            job_id = f"{prefix}{index}"
            self._scheduler.add_job(
                self._dispatch_post,
                trigger=trigger,
                id=job_id,
                kwargs={"scheduled_time": run_time},
            )
            self._logger.info("Scheduled post #%s for %s", index, run_time)

        if not run_times:
            self._logger.warning("No posts scheduled for %s (window too small or config mismatch)", target_date)

    def _localize(self, naive_dt: datetime) -> datetime:
        tz = self._config.scheduler.timezone
        if hasattr(tz, "localize"):
            return tz.localize(naive_dt)
        return naive_dt.replace(tzinfo=tz)

    def _generate_post_times(self, target_date: date) -> List[datetime]:
        window = self._config.scheduler.window

        start_dt = self._localize(datetime.combine(target_date, window.start))
        end_dt = self._localize(datetime.combine(target_date, window.end))

        time_span_seconds = int((end_dt - start_dt).total_seconds())
        if time_span_seconds <= 0:
            return []

        min_posts = self._config.scheduler.min_posts_per_day
        max_posts = self._config.scheduler.max_posts_per_day
        if max_posts <= 0:
            return []

        post_count = random.randint(max(0, min_posts), max_posts)
        if post_count == 0:
            return []

        post_count = min(post_count, time_span_seconds)  # ensure unique second values available
        selected_offsets = sorted(random.sample(range(time_span_seconds), post_count))
        scheduled_times = [start_dt + timedelta(seconds=offset) for offset in selected_offsets]
        return scheduled_times

    def _dispatch_post(self, scheduled_time: datetime) -> None:
        self._logger.info("Executing scheduled post at %s", scheduled_time)
        candidate = self._post_provider.get_next_post()
        if candidate is None:
            self._logger.error("No candidate available for scheduled posting")
            return

        if self._store.has_been_posted(candidate.text):
            self._logger.warning("Duplicate content detected, skipping tweet: %s", candidate.text)
            return

        try:
            self._post_to_twitter(candidate)
        except TwitterAPIError as exc:
            self._logger.error("Failed to publish tweet after retries: %s", exc)
            return

        self._store.mark_posted(candidate.text)
        self._logger.info("Posted tweet at %s: %s", scheduled_time, candidate.text)

    def _post_to_twitter(self, candidate: PostCandidate) -> None:
        extra = {**candidate.metadata}
        if extra:
            self._logger.debug("Posting tweet with metadata: %s", extra)
        self._twitter_client.post_tweet(candidate.text)
