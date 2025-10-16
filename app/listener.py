import os
import time
import logging
import signal
import sys
from datetime import datetime

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='{"timestamp":"%(asctime)s","level":"%(levelname)s","component":"listener","message":"%(message)s"}'
)
logger = logging.getLogger(__name__)

shutdown_requested = False

def signal_handler(signum, frame):
    global shutdown_requested
    logger.info(f"Received signal {signum}, shutting down gracefully...")
    shutdown_requested = True

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

def process_message(message):
    start_time = time.time()
    logger.info(f"Processing message: {message}")
    
    try:
        time.sleep(0.1)
        
        duration = time.time() - start_time
        logger.info(f"Message processed successfully in {duration:.3f}s")
        return True
    except Exception as e:
        duration = time.time() - start_time
        logger.error(f"Message processing failed after {duration:.3f}s: {str(e)}")
        return False

def main():
    queue_url = os.getenv("QUEUE_URL", "redis://redis:6379")
    logger.info(f"Listener started, connecting to queue: {queue_url}")
    logger.info("Listening for events from the message queue...")
    
    message_count = 0
    
    while not shutdown_requested:
        try:
            simulated_message = f"event_{message_count}"
            process_message(simulated_message)
            message_count += 1
            
            time.sleep(5)
            
        except Exception as e:
            logger.error(f"Listener error: {str(e)}")
            logger.info("Attempting to reconnect in 10s...")
            time.sleep(10)
    
    logger.info(f"Listener stopped after processing {message_count} messages")
    sys.exit(0)

if __name__ == "__main__":
    main()
