# Twitter Scheduler Service

This project provides a lightweight Twitter automation service that:

- Wraps the Twitter API using [Tweepy](https://www.tweepy.org/)
- Randomly schedules between one and five tweets per day within a configurable time window using [APScheduler](https://apscheduler.readthedocs.io/)
- Logs publishing activity and retries tweets with exponential backoff
- Prevents duplicate tweets by tracking previously published content

## Prerequisites

- Python 3.10 or later
- Twitter API credentials with write access (OAuth 1.0a)

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file and populate the following variables:

   ```dotenv
   TWITTER_API_KEY=your_api_key
   TWITTER_API_SECRET=your_api_secret
   TWITTER_ACCESS_TOKEN=your_access_token
   TWITTER_ACCESS_SECRET=your_access_secret
   # Optional overrides
   # TWITTER_TIMEZONE=America/New_York
   # TWITTER_POST_WINDOW_START=09:00
   # TWITTER_POST_WINDOW_END=17:00
   # TWITTER_MIN_POSTS_PER_DAY=1
   # TWITTER_MAX_POSTS_PER_DAY=5
   ```

## Usage

Populate `posts.json` with the tweets you would like to publish. The file can contain a simple list of strings or objects with a `text` field and optional metadata. Example:

```json
[
  "Hello Twitter!",
  { "text": "Remember to hydrate.", "campaign": "wellness" }
]
```

Start the scheduler:

```bash
python main.py
```

The service will:

1. Load the configuration and initialise logging.
2. Schedule a random number of posts for the current day within the configured window.
3. Refresh the schedule every day (midnight UTC by default).
4. Retry transient Twitter API failures with exponential backoff (configurable).
5. Log publishing activity to both stdout and `logs/twitter_scheduler.log`.

Posted tweets are recorded in `data/posted_posts.json` to prevent re-posting identical content.

## Configuration Options

All configuration can be supplied through environment variables. Key options include:

| Variable | Description | Default |
| --- | --- | --- |
| `TWITTER_TIMEZONE` | Timezone for computing daily windows | `UTC` |
| `TWITTER_POST_WINDOW_START` | Start of daily posting window (HH:MM) | `09:00` |
| `TWITTER_POST_WINDOW_END` | End of daily posting window (HH:MM) | `17:00` |
| `TWITTER_MIN_POSTS_PER_DAY` | Minimum tweets per day | `1` |
| `TWITTER_MAX_POSTS_PER_DAY` | Maximum tweets per day | `5` |
| `TWITTER_MAX_RETRIES` | Tweet retry attempts | `3` |
| `TWITTER_INITIAL_BACKOFF_SECONDS` | Initial retry delay | `5` |
| `TWITTER_BACKOFF_MULTIPLIER` | Exponential backoff multiplier | `2` |
| `TWITTER_MAX_BACKOFF_SECONDS` | Maximum retry delay | `60` |

Refer to `twitter_scheduler/config.py` for the complete list of configurable variables.

## Development Notes

- Logs are stored in `logs/twitter_scheduler.log`. The directory is ignored by Git except for a `.gitkeep` placeholder.
- The list of previously posted tweets is persisted at `data/posted_posts.json`.
- The scheduler can be cleanly stopped with `Ctrl+C` (SIGINT) or SIGTERM.
