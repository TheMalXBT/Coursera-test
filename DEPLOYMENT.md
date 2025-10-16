# Deployment Guide

This document provides comprehensive instructions for deploying the Coursera application across different environments and platforms.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Configuration](#configuration)
- [Docker Deployment](#docker-deployment)
- [Docker Compose Deployment](#docker-compose-deployment)
- [Kubernetes Deployment](#kubernetes-deployment)
- [Heroku/Platform Deployment](#herokuplatform-deployment)
- [Cron-based Scheduling](#cron-based-scheduling)
- [Health Checks](#health-checks)
- [Troubleshooting](#troubleshooting)

## Prerequisites

- Docker 20.10+ (for container deployments)
- Docker Compose 2.0+ (for compose deployments)
- Kubernetes 1.20+ (for k8s deployments)
- Python 3.11+ (for local development)

## Configuration

### Environment Variables

Copy the example environment file and customize it:

```bash
cp .env.example .env
```

Key configuration options:

| Variable | Description | Default |
|----------|-------------|---------|
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | INFO |
| `SCHEDULER_ENABLED` | Enable background scheduler | true |
| `SCHEDULER_INTERVAL` | Scheduler run interval in seconds | 3600 |
| `LISTENER_ENABLED` | Enable event listener | true |
| `QUEUE_URL` | Redis connection URL | redis://redis:6379 |
| `DATABASE_URL` | Database connection string | sqlite:///data/app.db |
| `HOST` | Server host binding | 0.0.0.0 |
| `PORT` | Server port | 8000 |

## Docker Deployment

### Building the Image

```bash
docker build -t coursera-app:latest .
```

### Running Different Components

#### Web Server

```bash
docker run -d \
  --name coursera-server \
  -p 8000:8000 \
  -e LOG_LEVEL=INFO \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  coursera-app:latest server
```

#### Scheduler

The scheduler runs periodic background tasks at configured intervals:

```bash
docker run -d \
  --name coursera-scheduler \
  -e LOG_LEVEL=INFO \
  -e SCHEDULER_INTERVAL=3600 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  coursera-app:latest scheduler
```

#### Listener

The listener processes events from a message queue asynchronously:

```bash
docker run -d \
  --name coursera-listener \
  -e LOG_LEVEL=INFO \
  -e QUEUE_URL=redis://redis:6379 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  --link redis:redis \
  coursera-app:latest listener
```

#### Combined Worker (Scheduler + Listener)

```bash
docker run -d \
  --name coursera-worker \
  -e LOG_LEVEL=INFO \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  coursera-app:latest worker
```

### Running Database Migrations

```bash
docker run --rm \
  -v $(pwd)/data:/app/data \
  coursera-app:latest migrate
```

## Docker Compose Deployment

Docker Compose provides the easiest way to run all services together.

### Starting All Services

```bash
docker-compose up -d
```

This starts:
- **app**: Web server on port 8000
- **scheduler**: Background task scheduler
- **listener**: Event queue processor
- **redis**: Message queue for async processing

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f scheduler
docker-compose logs -f listener
```

### Stopping Services

```bash
docker-compose down
```

### Scaling Services

```bash
# Scale web servers
docker-compose up -d --scale app=3

# Scale listeners for high throughput
docker-compose up -d --scale listener=5
```

## Kubernetes Deployment

### Prerequisites

Ensure you have:
- A Kubernetes cluster (minikube, GKE, EKS, AKS, etc.)
- `kubectl` configured to access your cluster
- Docker image pushed to a container registry

### Push Image to Registry

```bash
# Tag image
docker tag coursera-app:latest your-registry/coursera-app:latest

# Push to registry
docker push your-registry/coursera-app:latest
```

Update `k8s/*.yaml` files to reference your image.

### Deploy to Kubernetes

```bash
# Create namespace (optional)
kubectl create namespace coursera

# Apply ConfigMap
kubectl apply -f k8s/configmap.yaml

# Create secrets (update secrets.yaml.example first)
cp k8s/secrets.yaml.example k8s/secrets.yaml
# Edit secrets.yaml with your actual credentials
kubectl apply -f k8s/secrets.yaml

# Deploy application
kubectl apply -f k8s/deployment.yaml

# Deploy scheduler
kubectl apply -f k8s/scheduler.yaml

# Deploy listener
kubectl apply -f k8s/listener.yaml

# Optional: Deploy as CronJob instead of always-running scheduler
kubectl apply -f k8s/cronjob.yaml
```

### Verify Deployment

```bash
# Check pods
kubectl get pods

# Check services
kubectl get services

# View logs
kubectl logs -f deployment/coursera-app
kubectl logs -f deployment/coursera-scheduler
kubectl logs -f deployment/coursera-listener
```

### Accessing the Application

```bash
# Port forward for testing
kubectl port-forward service/coursera-app 8000:8000

# Or create an Ingress/LoadBalancer for production access
```

### Scaling

```bash
# Scale web servers
kubectl scale deployment coursera-app --replicas=5

# Scale listeners
kubectl scale deployment coursera-listener --replicas=3

# Note: Keep scheduler at 1 replica to avoid duplicate executions
```

## Heroku/Platform Deployment

The `Procfile` enables deployment to Heroku and similar platforms.

### Heroku Deployment

```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Add Redis addon
heroku addons:create heroku-redis:hobby-dev

# Set environment variables
heroku config:set LOG_LEVEL=INFO
heroku config:set SCHEDULER_ENABLED=true
heroku config:set LISTENER_ENABLED=true

# Deploy
git push heroku main

# Scale dynos
heroku ps:scale web=2 scheduler=1 listener=1
```

### Procfile Components

- `web`: HTTP server process
- `scheduler`: Background task scheduler
- `listener`: Event queue processor
- `release`: Database migration runner (runs before deployment)

## Cron-based Scheduling

For environments without persistent scheduler processes, use cron:

### Linux/macOS Cron

```bash
# Edit crontab
crontab -e

# Add scheduled task (runs every hour)
0 * * * * docker run --rm -v /path/to/data:/app/data coursera-app:latest scheduler >> /var/log/coursera-scheduler.log 2>&1
```

### Kubernetes CronJob

The `k8s/cronjob.yaml` file defines a CronJob that runs every 6 hours:

```bash
kubectl apply -f k8s/cronjob.yaml

# View scheduled jobs
kubectl get cronjobs

# View job history
kubectl get jobs
```

Adjust the schedule in `cronjob.yaml`:
- `"0 * * * *"` - Every hour
- `"*/30 * * * *"` - Every 30 minutes
- `"0 0 * * *"` - Daily at midnight
- `"0 0 * * 0"` - Weekly on Sunday

## Health Checks

The application exposes a `/health` endpoint for monitoring.

### HTTP Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Docker Health Check

Built into the Dockerfile:
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1
```

### Kubernetes Probes

Configured in deployment manifests:
- **Liveness Probe**: Restarts container if unhealthy
- **Readiness Probe**: Removes from service rotation if not ready

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker logs coursera-app

# Check with docker-compose
docker-compose logs app
```

### Scheduler Not Running

```bash
# Verify scheduler is enabled
docker exec coursera-scheduler env | grep SCHEDULER_ENABLED

# Check scheduler logs
docker logs coursera-scheduler
```

### Listener Not Processing Events

```bash
# Check Redis connectivity
docker exec coursera-listener redis-cli -h redis ping

# Check listener logs
docker logs coursera-listener

# Verify queue URL
docker exec coursera-listener env | grep QUEUE_URL
```

### Database Connection Issues

```bash
# Check database URL
docker exec coursera-app env | grep DATABASE_URL

# Check data volume
docker volume inspect coursera_data
```

### Kubernetes Pods Crashing

```bash
# Describe pod for events
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>

# Check resource limits
kubectl top pods
```

### Performance Issues

1. **Scale horizontally**: Add more replicas
2. **Check resource limits**: Adjust CPU/memory in k8s manifests
3. **Monitor logs**: Look for errors or slow queries
4. **Database optimization**: Add indexes, optimize queries
5. **Queue monitoring**: Check Redis memory usage and queue depth

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- See [README.md](README.md) for operational guidance and monitoring
