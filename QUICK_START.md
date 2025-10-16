# Quick Start Guide

This guide will help you get the Coursera application up and running in minutes.

## Prerequisites

- Docker and Docker Compose installed
- Or Kubernetes cluster access (for k8s deployment)

## 1. Docker Compose (Easiest)

```bash
# Copy environment file
cp .env.example .env

# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f

# Access the application
curl http://localhost:8000/health
```

This starts:
- Web server on port 8000
- Background scheduler (runs every hour by default)
- Event listener (processes queue messages)
- Redis message queue

## 2. Docker Only

```bash
# Build the image
docker build -t coursera-app:latest .

# Run web server
docker run -d -p 8000:8000 --name coursera-app coursera-app:latest

# Run scheduler
docker run -d --name coursera-scheduler coursera-app:latest scheduler

# Run listener
docker run -d --name coursera-listener coursera-app:latest listener
```

## 3. Kubernetes

```bash
# Apply configurations
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/scheduler.yaml
kubectl apply -f k8s/listener.yaml

# Check status
kubectl get pods
kubectl get services

# Access application
kubectl port-forward service/coursera-app 8000:8000
```

## Entrypoint Modes

The `entrypoint.sh` script supports multiple modes:

```bash
# Web server (default)
./entrypoint.sh server

# Background scheduler - runs periodic tasks
./entrypoint.sh scheduler

# Event listener - processes queue messages
./entrypoint.sh listener

# Combined worker - both scheduler and listener
./entrypoint.sh worker

# Database migrations
./entrypoint.sh migrate
```

## What's Included

### Scheduler
- Runs background tasks at configurable intervals
- Handles data cleanup, report generation, etc.
- Configure with `SCHEDULER_INTERVAL` environment variable

### Listener
- Processes events from Redis queue
- Handles asynchronous tasks
- Scales horizontally for high throughput

## Next Steps

- Read [README.md](README.md) for operational guidance
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions
- Review `.env.example` for configuration options
- Customize the application code in `app/` directory

## Monitoring

### Health Check
```bash
curl http://localhost:8000/health
```

### View Logs
```bash
# Docker Compose
docker-compose logs -f scheduler
docker-compose logs -f listener

# Docker
docker logs -f coursera-scheduler
docker logs -f coursera-listener

# Kubernetes
kubectl logs -f deployment/coursera-scheduler
kubectl logs -f deployment/coursera-listener
```

## Stopping Services

```bash
# Docker Compose
docker-compose down

# Docker
docker stop coursera-app coursera-scheduler coursera-listener

# Kubernetes
kubectl delete -f k8s/
```
