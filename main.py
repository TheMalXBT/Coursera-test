from __future__ import annotations

import signal
import sys
import time

from twitter_scheduler import SchedulerApp, load_config
from twitter_scheduler.logging_setup import configure_logging, get_logger


def main() -> int:
    config = load_config()
    configure_logging(config.logging.log_file)
    logger = get_logger(__name__)

    app = SchedulerApp(config)
    app.start()

    stop = False

    def _handle_signal(signum, frame):  # pragma: no cover - signal handlers
        nonlocal stop
        logger.info("Received signal %s - shutting down", signum)
        stop = True

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    try:
        while not stop:
            time.sleep(1)
    finally:
        app.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
