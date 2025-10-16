from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S%z"


def configure_logging(log_file: Path, level: int = logging.INFO, console: bool = True) -> None:
    """Configure application wide logging.

    Parameters
    ----------
    log_file: Path
        File path for rotating log handler.
    level: int
        Logging level to apply.
    console: bool
        Whether to also log to stderr.
    """

    log_file.parent.mkdir(parents=True, exist_ok=True)

    handlers = []
    file_handler = RotatingFileHandler(log_file, maxBytes=1_048_576, backupCount=5)
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))
    handlers.append(file_handler)

    if console:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))
        handlers.append(console_handler)

    logging.basicConfig(level=level, handlers=handlers, force=True)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Utility to fetch a configured logger."""

    return logging.getLogger(name)
