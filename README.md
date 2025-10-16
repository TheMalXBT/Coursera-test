# Alt Timeline Bot

This repository provides the initial Python scaffold for the Alt Timeline Bot, an automation project intended to curate and publish posts to Twitter (X) timelines. The scaffold includes a configurable project structure, environment management, and guidance for extending the bot.

## Project Structure

```
.
├── .env.example        # Template for required runtime settings
├── pyproject.toml      # Project metadata and dependencies
├── src/
│   └── alt_timeline_bot/
│       ├── __init__.py
│       └── config.py   # Configuration loading utilities
└── README.md
```

## Prerequisites

- Python 3.10 or newer
- `pip` (comes bundled with modern Python distributions)

## Environment Setup

1. **Create a virtual environment** (recommended):

   ```bash
   python -m venv .venv
   ```

2. **Activate the virtual environment**:

   - macOS/Linux:

     ```bash
     source .venv/bin/activate
     ```

   - Windows (PowerShell):

     ```powershell
     .venv\Scripts\Activate.ps1
     ```

3. **Install the project in editable mode**:

   ```bash
   pip install -e .
   ```

This installs the package along with its runtime dependency, [`python-dotenv`](https://github.com/theskumar/python-dotenv), which enables automatic loading of environment variables from a `.env` file.

## Configuration

1. Copy the example environment file and adjust it to match your credentials and preferences:

   ```bash
   cp .env.example .env
   ```

2. Update `.env` with your values. The fields are described below:

| Variable | Description |
| --- | --- |
| `TWITTER_API_KEY` | Twitter (X) API key for the bot. |
| `TWITTER_API_SECRET` | Twitter (X) API secret key. |
| `TWITTER_ACCESS_TOKEN` | Access token associated with the bot account. |
| `TWITTER_ACCESS_SECRET` | Access token secret for the account. |
| `POST_LIMIT_DAILY` | Maximum number of posts the bot may create per day. |
| `POST_LIMIT_PER_RUN` | Maximum number of posts permitted during a single execution of the bot. |
| `LOG_LEVEL` | Logging verbosity (e.g. `DEBUG`, `INFO`, `WARNING`). |
| `LOG_FORMAT` | Python logging format string. |

The application automatically loads the `.env` file and securely retrieves these values. Secrets should **never** be committed to version control.

## Using the Configuration Module

The `src/alt_timeline_bot/config.py` module provides a single entry point, `load_config`, which reads and validates environment variables and returns typed configuration objects. Example usage:

```python
from alt_timeline_bot import load_config

config = load_config()
print(config.twitter.api_key)
print(config.posting.daily_limit)
print(config.logging.level)
```

`load_config` caches the configuration, so repeated calls reuse the same parsed values. Raise `ConfigError` exceptions if required settings are missing or invalid.

## Next Steps

With the scaffold in place you can begin implementing the bot's core functionality inside the `src/alt_timeline_bot` package. Add modules for authentication, scheduling, and posting logic, and extend the configuration objects as new settings are required.
