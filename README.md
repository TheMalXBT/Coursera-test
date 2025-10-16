# Coursera Application

A production-ready application template with built-in scheduler and event listener capabilities, designed for scalable deployment across various platforms.

## Overview

This application provides a microservices architecture with three main components:

- **Web Server**: HTTP API server for handling requests
- **Scheduler**: Background task processor for periodic jobs
- **Listener**: Event-driven worker for asynchronous queue processing

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd coursera-test

# Copy environment configuration
cp .env.example .env

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access the application
curl http://localhost:8000/health
```

### Using Docker

```bash
# Build the image
docker build -t coursera-app:latest .

# Run the web server
docker run -d -p 8000:8000 --name coursera-app coursera-app:latest

# Run the scheduler
docker run -d --name coursera-scheduler coursera-app:latest scheduler

# Run the listener
docker run -d --name coursera-listener coursera-app:latest listener
```

## Architecture Components

### 1. Web Server

The main HTTP server that handles API requests and serves as the primary interface to the application.

**Features:**
- RESTful API endpoints
- Health check endpoint (`/health`)
- Request logging and error handling
- Automatic request validation

**Default Port:** 8000

### 2. Scheduler

A background service that executes periodic tasks at configured intervals.

**Use Cases:**
- Data cleanup and maintenance
- Report generation
- Periodic data synchronization
- Cache warming
- Scheduled notifications

**Key Features:**
- Configurable execution interval
- Graceful shutdown handling
- Error recovery and retry logic
- Task execution logging

The scheduler runs as a separate process and can be deployed independently or alongside the main application.

### 3. Listener

An event-driven worker that processes messages from a queue system (Redis by default).

**Use Cases:**
- Asynchronous task processing
- Event-driven workflows
- Distributed job processing
- Real-time data processing
- Message queue consumption

**Key Features:**
- Redis queue integration
- Concurrent message processing
- Dead letter queue support
- Automatic reconnection
- Message acknowledgment

The listener enables asynchronous, non-blocking operations by consuming events from a message queue and processing them in the background.

## Deployment

For comprehensive deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

### Quick Deployment Options

| Platform | Command | Documentation |
|----------|---------|---------------|
| Docker Compose | `docker-compose up -d` | [DEPLOYMENT.md#docker-compose-deployment](DEPLOYMENT.md#docker-compose-deployment) |
| Kubernetes | `kubectl apply -f k8s/` | [DEPLOYMENT.md#kubernetes-deployment](DEPLOYMENT.md#kubernetes-deployment) |
| Heroku | `git push heroku main` | [DEPLOYMENT.md#herokuplatform-deployment](DEPLOYMENT.md#herokuplatform-deployment) |
| Docker | `docker run coursera-app:latest` | [DEPLOYMENT.md#docker-deployment](DEPLOYMENT.md#docker-deployment) |

### Component Modes

The entrypoint script (`entrypoint.sh`) supports multiple operational modes:

```bash
# Start web server (default)
./entrypoint.sh server

# Start scheduler only
./entrypoint.sh scheduler

# Start listener only
./entrypoint.sh listener

# Start both scheduler and listener
./entrypoint.sh worker

# Run database migrations
./entrypoint.sh migrate
```

## Configuration

### Environment Variables

Core configuration options:

```bash
# Application
LOG_LEVEL=INFO              # Logging verbosity (DEBUG, INFO, WARNING, ERROR)
APP_ENV=production          # Environment (development, staging, production)

# Server
HOST=0.0.0.0               # Server bind address
PORT=8000                  # Server port

# Scheduler
SCHEDULER_ENABLED=true     # Enable/disable scheduler
SCHEDULER_INTERVAL=3600    # Run interval in seconds (default: 1 hour)

# Listener
LISTENER_ENABLED=true      # Enable/disable listener
QUEUE_URL=redis://redis:6379  # Message queue connection URL

# Database
DATABASE_URL=sqlite:///data/app.db  # Database connection string

# Monitoring
ENABLE_METRICS=true        # Enable Prometheus metrics
METRICS_PORT=9090          # Metrics endpoint port
```

See `.env.example` for complete configuration options.

## Operational Guidance

### Monitoring

#### Health Checks

All components expose health endpoints for monitoring:

```bash
# Application health
curl http://localhost:8000/health

# Expected response
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "components": {
    "database": "connected",
    "queue": "connected"
  }
}
```

#### Metrics and Monitoring

The application integrates with standard monitoring tools:

**Prometheus Metrics:**
- HTTP request duration and counts
- Task execution time
- Queue depth and processing rate
- Error rates and counts
- Database connection pool status

**Access metrics:**
```bash
curl http://localhost:9090/metrics
```

#### Log Aggregation

Logs are written to:
- **stdout/stderr**: Container logs (Docker/Kubernetes)
- **File system**: `./logs/` directory (persistent storage)

**Log Format:**
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "INFO",
  "component": "scheduler",
  "message": "Task executed successfully",
  "duration_ms": 250,
  "task_id": "abc123"
}
```

**Viewing logs:**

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

### Logging Best Practices

1. **Log Levels:**
   - `DEBUG`: Detailed diagnostic information
   - `INFO`: General operational messages
   - `WARNING`: Warning messages for potential issues
   - `ERROR`: Error events that might still allow the application to continue

2. **Structured Logging:**
   - All logs use JSON format for easy parsing
   - Include contextual information (request_id, user_id, task_id)
   - Log execution time for performance monitoring

3. **Log Retention:**
   - Rotate logs daily
   - Keep logs for 30 days (configurable)
   - Archive older logs to object storage

4. **Sensitive Data:**
   - Never log passwords, tokens, or PII
   - Mask sensitive fields in log output
   - Use secure logging for audit trails

### Performance Monitoring

#### Key Metrics to Monitor

**Application Metrics:**
- Request rate (requests/second)
- Response time (p50, p95, p99)
- Error rate (percentage)
- Active connections

**Scheduler Metrics:**
- Task execution duration
- Task success/failure rate
- Scheduled task backlog
- Execution frequency

**Listener Metrics:**
- Messages processed per second
- Queue depth/backlog
- Processing time per message
- Failed message count

**System Metrics:**
- CPU usage
- Memory usage
- Disk I/O
- Network I/O

#### Alerting

Recommended alerts:

```yaml
# High error rate
alert: HighErrorRate
expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
severity: warning

# Scheduler not running
alert: SchedulerNotExecuting
expr: time() - scheduler_last_execution_timestamp > 7200
severity: critical

# High queue depth
alert: HighQueueDepth
expr: queue_depth > 1000
severity: warning

# Service down
alert: ServiceDown
expr: up{job="coursera-app"} == 0
severity: critical
```

### Scaling Guidelines

#### Horizontal Scaling

**Web Server:**
- Scale based on CPU and request rate
- Recommended: 2+ replicas for high availability
- Load balance using round-robin or least-connections

**Listener:**
- Scale based on queue depth and processing time
- Add replicas when queue depth consistently > 100
- Ensure idempotent message processing

**Scheduler:**
- Keep at 1 replica to avoid duplicate execution
- Use leader election for high availability
- Alternative: Use Kubernetes CronJob instead

#### Vertical Scaling

Adjust resource limits based on workload:

```yaml
# Light workload
resources:
  requests: { memory: "128Mi", cpu: "100m" }
  limits: { memory: "512Mi", cpu: "500m" }

# Heavy workload
resources:
  requests: { memory: "512Mi", cpu: "500m" }
  limits: { memory: "2Gi", cpu: "2000m" }
```

### Backup and Recovery

#### Data Backup

```bash
# Backup database
docker exec coursera-app python -m app.backup --output /data/backups/

# Backup with docker-compose
docker-compose exec app python -m app.backup

# Copy backup files
docker cp coursera-app:/data/backups/ ./backups/
```

#### Disaster Recovery

1. **Database restore:**
```bash
docker exec coursera-app python -m app.restore --input /data/backups/latest.sql
```

2. **Configuration restore:**
```bash
# Restore from version control
git checkout production
docker-compose up -d
```

3. **Data volume recovery:**
```bash
# Restore from backup
docker run --rm -v coursera_data:/data -v $(pwd)/backups:/backup \
  alpine sh -c "cd /data && tar xzf /backup/data-backup.tar.gz"
```

### Security Considerations

1. **Environment Variables:**
   - Never commit `.env` files to version control
   - Use secret management (AWS Secrets Manager, HashiCorp Vault)
   - Rotate credentials regularly

2. **Container Security:**
   - Run as non-root user
   - Scan images for vulnerabilities
   - Keep base images updated
   - Use minimal base images

3. **Network Security:**
   - Use TLS for all external communication
   - Implement network policies in Kubernetes
   - Restrict access to internal services
   - Use API authentication and authorization

4. **Logging Security:**
   - Encrypt logs at rest
   - Secure log transmission
   - Implement access controls
   - Audit log access

### Maintenance

#### Regular Maintenance Tasks

**Daily:**
- Monitor error rates and alerts
- Check queue depth
- Review application logs

**Weekly:**
- Review performance metrics
- Check disk usage
- Update dependencies (security patches)

**Monthly:**
- Capacity planning review
- Security audit
- Backup verification
- Update base images

#### Update Strategy

```bash
# Pull latest changes
git pull origin main

# Build new image
docker build -t coursera-app:v2.0 .

# Rolling update (Kubernetes)
kubectl set image deployment/coursera-app app=coursera-app:v2.0

# Zero-downtime update (Docker Compose)
docker-compose up -d --no-deps --build app
```

## Development

### Local Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run locally
python -m app.server
```

### Testing

```bash
# Run unit tests
pytest tests/

# Run with coverage
pytest --cov=app tests/

# Run integration tests
pytest tests/integration/
```

## Troubleshooting

### Common Issues

**Issue: Container exits immediately**
```bash
# Check logs
docker logs coursera-app

# Run in foreground for debugging
docker run --rm coursera-app:latest
```

**Issue: Scheduler not executing tasks**
```bash
# Verify environment variable
docker exec coursera-scheduler env | grep SCHEDULER_ENABLED

# Check scheduler logs
docker logs coursera-scheduler
```

**Issue: Listener not processing messages**
```bash
# Check Redis connectivity
docker exec coursera-listener redis-cli -h redis ping

# Verify queue URL
docker exec coursera-listener env | grep QUEUE_URL
```

**Issue: High memory usage**
```bash
# Check container stats
docker stats coursera-app

# Adjust memory limits in docker-compose.yml or k8s manifests
```

For more troubleshooting guidance, see [DEPLOYMENT.md#troubleshooting](DEPLOYMENT.md#troubleshooting).

## Support and Contributing

### Getting Help

- Check [DEPLOYMENT.md](DEPLOYMENT.md) for deployment-specific issues
- Review logs for error messages and stack traces
- Check environment variable configuration

### Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

[Add your license information here]

## Additional Resources

- [Deployment Guide](DEPLOYMENT.md) - Comprehensive deployment instructions
- [Docker Documentation](https://docs.docker.com/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Redis Documentation](https://redis.io/documentation)
