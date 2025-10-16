#!/bin/bash
set -e

echo "Starting Coursera Application..."
echo "Mode: ${1:-server}"

case "$1" in
  server)
    echo "Starting web server..."
    exec python -m app.server
    ;;
  scheduler)
    echo "Starting scheduler..."
    echo "The scheduler runs periodic tasks at configured intervals"
    echo "It processes background jobs, cleanups, and scheduled operations"
    exec python -m app.scheduler
    ;;
  listener)
    echo "Starting event listener..."
    echo "The listener consumes messages from the queue and processes events"
    echo "It handles asynchronous tasks and event-driven workflows"
    exec python -m app.listener
    ;;
  worker)
    echo "Starting combined worker (scheduler + listener)..."
    echo "Running both scheduler and listener in parallel"
    python -m app.scheduler &
    SCHEDULER_PID=$!
    python -m app.listener &
    LISTENER_PID=$!
    
    trap "kill $SCHEDULER_PID $LISTENER_PID 2>/dev/null" EXIT INT TERM
    
    wait $SCHEDULER_PID $LISTENER_PID
    ;;
  migrate)
    echo "Running database migrations..."
    exec python -m app.migrate
    ;;
  *)
    echo "Usage: $0 {server|scheduler|listener|worker|migrate}"
    echo "  server    - Start the web server (default)"
    echo "  scheduler - Start the background scheduler for periodic tasks"
    echo "  listener  - Start the event listener for queue processing"
    echo "  worker    - Start both scheduler and listener"
    echo "  migrate   - Run database migrations"
    exit 1
    ;;
esac
