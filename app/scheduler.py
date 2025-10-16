import os
import time
import logging
import signal
import sys
from datetime import datetime

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='{"timestamp":"%(asctime)s","level":"%(levelname)s","component":"scheduler","message":"%(message)s"}'
)
logger = logging.getLogger(__name__)

shutdown_requested = False

def signal_handler(signum, frame):
    global shutdown_requested
    logger.info(f"Received signal {signum}, shutting down gracefully...")
    shutdown_requested = True

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

def run_scheduled_task():
    start_time = time.time()
    logger.info("Executing scheduled task...")
    
    try:
        logger.info("Processing data cleanup...")
        logger.info("Generating reports...")
        logger.info("Synchronizing data...")
        
        duration = time.time() - start_time
        logger.info(f"Scheduled task completed successfully in {duration:.2f}s")
        return True
    except Exception as e:
        duration = time.time() - start_time
        logger.error(f"Scheduled task failed after {duration:.2f}s: {str(e)}")
        return False

def main():
    interval = int(os.getenv("SCHEDULER_INTERVAL", "3600"))
    logger.info(f"Scheduler started with interval: {interval}s")
    
    while not shutdown_requested:
        try:
            run_scheduled_task()
            
            logger.info(f"Waiting {interval}s until next execution...")
            for _ in range(interval):
                if shutdown_requested:
                    break
                time.sleep(1)
                
        except Exception as e:
            logger.error(f"Scheduler error: {str(e)}")
            time.sleep(60)
    
    logger.info("Scheduler stopped")
    sys.exit(0)

if __name__ == "__main__":
    main()
