# Production Deployment Guide

This guide covers deploying the Game Leaderboard API to production with Celery workers, Redis, and MongoDB.

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- At least 4GB RAM available
- Ports 8000, 5555, 6379, 27017 available

### 1. Deploy to Production

```bash
# Linux/Mac
./deploy.sh deploy

# Windows
deploy.bat deploy
```

### 2. Check Status

```bash
# Linux/Mac
./deploy.sh status

# Windows
deploy.bat status
```

### 3. View Logs

```bash
# All services
./deploy.sh logs

# Specific service
./deploy.sh logs api
./deploy.sh logs celery-worker
```

## 🏗️ Architecture

The production environment consists of:

- **API Service**: FastAPI application (port 8000)
- **Celery Worker**: Background task processing
- **Celery Beat**: Scheduled task scheduler
- **Redis**: Message broker and result backend
- **MongoDB**: Data persistence
- **Flower**: Celery monitoring (port 5555)

## 📁 File Structure

```
├── Dockerfile                 # FastAPI application container
├── Dockerfile.celery         # Celery worker container
├── docker-compose.prod.yml   # Production orchestration
├── env.production            # Production environment variables
├── start_production.py       # Production FastAPI startup
├── start_celery.py          # Celery worker startup
├── deploy.sh                 # Linux/Mac deployment script
└── deploy.bat               # Windows deployment script
```

## ⚙️ Configuration

### Environment Variables

Copy `env.production` to `.env` and customize:

```bash
# Core settings
ENVIRONMENT=production
DEBUG=false

# Redis
REDIS_HOST=redis
REDIS_PASSWORD=your_secure_password

# MongoDB
MONGO_ROOT_USERNAME=admin
MONGO_ROOT_PASSWORD=your_secure_password

# Celery
CELERY_WORKER_CONCURRENCY=4
CELERY_MAX_TASKS_PER_CHILD=1000

# Security
CORS_ORIGINS=["https://yourdomain.com"]
```

### Scaling

Scale Celery workers for higher throughput:

```bash
# Scale to 3 workers
./deploy.sh scale celery-worker 3

# Scale API service (with load balancer)
./deploy.sh scale api 2
```

## 🔧 Management Commands

### Service Management

```bash
# Start all services
./deploy.sh deploy

# Stop all services
./deploy.sh stop

# Restart all services
./deploy.sh restart

# Update services
./deploy.sh update
```

### Monitoring

```bash
# Check service status
./deploy.sh status

# View real-time logs
./deploy.sh logs

# Monitor specific service
./deploy.sh logs celery-worker
```

## 📊 Monitoring & Health Checks

### Health Endpoints

- **API Health**: `http://localhost:8000/health`
- **Celery Monitoring**: `http://localhost:5555`

### Metrics

The application exposes Prometheus metrics at `/metrics` for monitoring.

### Logs

All services log to stdout/stderr for Docker log aggregation.

## 🔒 Security Considerations

### Production Hardening

1. **Change Default Passwords**: Update MongoDB and Redis passwords
2. **Network Security**: Use internal Docker networks
3. **CORS Configuration**: Restrict to specific domains
4. **Environment Variables**: Use secure secret management
5. **Container Security**: Run as non-root user

### SSL/TLS

For production HTTPS:

```yaml
# Add to docker-compose.prod.yml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./ssl:/etc/nginx/ssl
      - ./nginx.conf:/etc/nginx/nginx.conf
```

## 📈 Performance Tuning

### Celery Optimization

```python
# In start_celery.py
celery_app.worker_main([
    'worker',
    '--concurrency=8',  # Adjust based on CPU cores
    '--max-tasks-per-child=2000',  # Restart frequency
    '--prefetch-multiplier=1',  # Task distribution
])
```

### Redis Optimization

```yaml
# In docker-compose.prod.yml
redis:
  command: >
    redis-server 
    --appendonly yes 
    --maxmemory 512mb 
    --maxmemory-policy allkeys-lru
    --save 900 1
    --save 300 10
```

### MongoDB Optimization

```yaml
# In docker-compose.prod.yml
mongodb:
  environment:
    MONGO_INITDB_ROOT_USERNAME: admin
    MONGO_INITDB_ROOT_PASSWORD: password
  command: >
    mongod 
    --wiredTigerCacheSizeGB 1
    --maxInMemorySortGB 1
```

## 🚨 Troubleshooting

### Common Issues

1. **Port Conflicts**: Ensure ports are available
2. **Memory Issues**: Increase Docker memory limits
3. **Connection Errors**: Check service dependencies
4. **Task Failures**: Monitor Celery worker logs

### Debug Mode

For troubleshooting, temporarily enable debug:

```bash
# Edit .env
DEBUG=true
LOG_LEVEL=DEBUG

# Restart services
./deploy.sh restart
```

### Log Analysis

```bash
# Follow all logs
./deploy.sh logs

# Check specific service errors
./deploy.sh logs celery-worker | grep ERROR

# Monitor API requests
./deploy.sh logs api | grep "HTTP"
```

## 🔄 Updates & Maintenance

### Rolling Updates

```bash
# Update and restart
./deploy.sh update

# Zero-downtime update (with load balancer)
docker compose -f docker-compose.prod.yml up -d --no-deps --build api
```

### Backup Strategy

```bash
# MongoDB backup
docker exec game-leaderboard-mongodb-prod mongodump --out /backup

# Redis backup
docker exec game-leaderboard-redis-prod redis-cli BGSAVE
```

## 📚 Additional Resources

- [FastAPI Production Deployment](https://fastapi.tiangolo.com/deployment/)
- [Celery Production Guide](https://docs.celeryproject.org/en/stable/userguide/deployment.html)
- [Docker Production Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Redis Production Tuning](https://redis.io/topics/optimization)

## 🆘 Support

For production issues:

1. Check service logs: `./deploy.sh logs`
2. Verify health endpoints
3. Check resource usage: `docker stats`
4. Review configuration files
5. Check network connectivity between services
