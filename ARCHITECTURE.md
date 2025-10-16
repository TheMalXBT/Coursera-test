# Architecture Overview

## System Architecture

The Coursera application follows a microservices architecture with three main components that can be deployed independently or together.

```
┌─────────────────────────────────────────────────────────────────┐
│                     Load Balancer / Ingress                      │
└───────────────────────────┬─────────────────────────────────────┘
│
┌───────────────────────────▼─────────────────────────────────────┐
│                        Web Server                                │
│                    (FastAPI - Port 8000)                         │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   /health    │  │  API Routes  │  │   /metrics   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└───────────────────────┬───────────────────┬─────────────────────┘
│                       │
┌───────────────────────▼─────┐   ┌─────────▼─────────────────────┐
│       Database              │   │     Redis Queue               │
│   (SQLite/PostgreSQL)       │   │  (Message Broker)             │
└─────────────────────────────┘   └───────┬───────────────────────┘
│
┌─────────────────────┬───────────────────────────┐
│                     │                           │
┌─────────────▼──────────┐           ┌───────────▼──────────┐
│     Scheduler          │           │      Listener         │
│  (Background Tasks)    │           │  (Event Processor)    │
│                        │           │                       │
│  ┌──────────────────┐ │           │  ┌─────────────────┐ │
│  │ Periodic Jobs    │ │           │  │ Queue Consumer  │ │
│  │ - Data Cleanup   │ │           │  │ - Async Tasks   │ │
│  │ - Report Gen     │ │           │  │ - Event Handler │ │
│  │ - Sync Tasks     │ │           │  │ - Job Processor │ │
│  └──────────────────┘ │           │  └─────────────────┘ │
└────────────────────────┘           └──────────────────────┘
```

## Component Details

### 1. Web Server
**Technology**: FastAPI + Uvicorn  
**Port**: 8000  
**Purpose**: HTTP API server

**Responsibilities**:
- Handle HTTP requests
- API endpoint routing
- Request validation
- Health checks
- Metrics exposure

**Scaling**: Horizontal (multiple replicas)

### 2. Scheduler
**Technology**: Python with schedule library  
**Purpose**: Periodic task execution

**Responsibilities**:
- Execute tasks at configured intervals
- Data cleanup and maintenance
- Report generation
- Scheduled synchronization
- Cache warming

**Scaling**: Single instance (or use leader election)  
**Alternative**: Kubernetes CronJob for cron-based execution

### 3. Listener
**Technology**: Python with Redis client  
**Purpose**: Asynchronous event processing

**Responsibilities**:
- Consume messages from Redis queue
- Process events asynchronously
- Handle distributed jobs
- Event-driven workflows
- Long-running tasks

**Scaling**: Horizontal (multiple replicas for throughput)

### 4. Redis
**Technology**: Redis 7  
**Purpose**: Message queue and cache

**Responsibilities**:
- Message broker for async tasks
- Event queue for listener
- Caching layer (optional)
- Session storage (optional)

**Scaling**: Redis Cluster or Sentinel for HA

### 5. Database
**Technology**: SQLite (dev) / PostgreSQL (prod)  
**Purpose**: Persistent data storage

**Responsibilities**:
- Application data persistence
- Transaction management
- Data integrity

**Scaling**: Read replicas, connection pooling

## Deployment Patterns

### Pattern 1: Monolithic (All-in-One)
```yaml
services:
  app:
    command: ["worker"]  # Runs server + scheduler + listener
```
**Use Case**: Development, small deployments  
**Pros**: Simple, minimal resources  
**Cons**: No independent scaling, single point of failure

### Pattern 2: Microservices (Recommended)
```yaml
services:
  web:
    command: ["server"]
  scheduler:
    command: ["scheduler"]
  listener:
    command: ["listener"]
```
**Use Case**: Production environments  
**Pros**: Independent scaling, fault isolation  
**Cons**: More complex, requires orchestration

### Pattern 3: Hybrid
```yaml
services:
  web:
    command: ["server"]
    replicas: 3
  worker:
    command: ["worker"]  # Combined scheduler + listener
    replicas: 1
```
**Use Case**: Medium-scale deployments  
**Pros**: Balance of simplicity and scalability  
**Cons**: Limited scheduler scaling

### Pattern 4: Serverless Scheduler
```yaml
# Kubernetes CronJob for scheduler
# Always-running listener deployment
```
**Use Case**: Cost-optimized, infrequent tasks  
**Pros**: Resource efficient, no idle processes  
**Cons**: Cold start delays, limited for frequent tasks

## Data Flow

### Synchronous Request Flow
```
Client → Load Balancer → Web Server → Database → Response
1. Client sends HTTP request
2. Web server processes request
3. Database query executed
4. Response returned to client
```

### Asynchronous Task Flow
```
Web Server → Redis Queue → Listener → Database
1. Web server receives request
2. Task queued in Redis
3. Quick response to client
4. Listener processes task in background
5. Results stored in database
```

### Scheduled Task Flow
```
Scheduler → Database → Optional Queue
1. Scheduler triggers on interval
2. Task logic executed
3. Database operations performed
4. Optional: Queue jobs for listener
```

## Environment Configuration

### Development
```yaml
app: 1 replica
scheduler: 1 replica
listener: 1 replica
redis: Single instance
database: SQLite
```

### Staging
```yaml
app: 2 replicas
scheduler: 1 replica
listener: 2 replicas
redis: Single instance
database: PostgreSQL
```

### Production
```yaml
app: 3+ replicas (auto-scaling)
scheduler: 1 replica (leader election)
listener: 5+ replicas (based on queue depth)
redis: Cluster/Sentinel (HA)
database: PostgreSQL with replicas
```

## Monitoring Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Monitoring Stack                          │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Prometheus  │  │   Grafana    │  │  AlertManager│     │
│  │   (Metrics)  │  │  (Dashboards)│  │   (Alerts)   │     │
│  └──────┬───────┘  └──────────────┘  └──────────────┘     │
│         │                                                   │
└─────────┼───────────────────────────────────────────────────┘
│
┌─────────▼─────────────────────────────────────────────────────┐
│                    Application Components                      │
│                                                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │  Web Server  │  │  Scheduler   │  │   Listener   │       │
│  │  /metrics    │  │  /metrics    │  │  /metrics    │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└────────────────────────────────────────────────────────────────┘
```

### Key Metrics
- Request rate and latency
- Error rates
- Queue depth
- Task execution time
- Resource utilization (CPU, memory)

## Security Architecture

### Network Security
```
Internet → Load Balancer (TLS) → Internal Network
- Public access only through load balancer
- Internal services use private network
- Network policies restrict inter-service communication
```

### Authentication & Authorization
- API authentication via tokens/API keys
- Role-based access control (RBAC)
- Secret management for credentials

### Data Security
- TLS for data in transit
- Encryption for sensitive data at rest
- Secure environment variable handling
- Regular security scanning

## Disaster Recovery

### Backup Strategy
- Database: Automated daily backups
- Configuration: Version controlled
- Logs: Centralized log aggregation
- Data volumes: Snapshot-based backups

### Recovery Time Objectives
- **RTO** (Recovery Time): < 1 hour
- **RPO** (Recovery Point): < 24 hours
- Automated failover for critical components
- Multi-region deployment for HA

## Technology Stack Summary

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Server | FastAPI | REST API |
| Scheduler | Python + schedule | Periodic tasks |
| Listener | Python + Redis client | Event processing |
| Queue | Redis | Message broker |
| Database | PostgreSQL/SQLite | Data persistence |
| Container | Docker | Containerization |
| Orchestration | Kubernetes/Docker Compose | Deployment |
| Monitoring | Prometheus + Grafana | Observability |
| Logging | JSON structured logs | Debugging/audit |

## Scaling Strategies

### Horizontal Scaling
- **Web Server**: Based on request rate and CPU
- **Listener**: Based on queue depth and processing time
- **Scheduler**: Keep at 1 (use leader election if needed)

### Vertical Scaling
- Increase CPU/memory limits when:
  - Processing complex requests
  - Handling large datasets
  - Memory-intensive operations

### Auto-scaling Rules
```yaml
# Kubernetes HPA example
- Scale up when CPU > 70% for 2 minutes
- Scale down when CPU < 30% for 5 minutes
- Min replicas: 2
- Max replicas: 10
```

## Best Practices

1. **Deployment**
   - Use rolling updates for zero downtime
   - Always test in staging first
   - Maintain separate environments (dev/staging/prod)

2. **Monitoring**
   - Set up alerts for critical metrics
   - Monitor queue depth continuously
   - Track error rates and latency

3. **Scaling**
   - Scale web servers based on traffic patterns
   - Scale listeners based on queue backlog
   - Keep scheduler at single instance

4. **Security**
   - Rotate credentials regularly
   - Use secret management systems
   - Keep base images updated
   - Scan for vulnerabilities

5. **Maintenance**
   - Regular database backups
   - Log rotation and retention
   - Dependency updates
   - Capacity planning reviews
