# VTech Deployment Guide

## Prerequisites

- Docker and Docker Compose (v2+)
- Python 3.12+
- PostgreSQL 16 (for local dev)
- A domain name pointing to your server
- AWS CLI (for S3 backups, optional)
- `doctl` (for DigitalOcean deployment, optional)

## Quick Start (Local Development)

```bash
# 1. Clone and enter the project
git clone <repo> && cd VTech

# 2. Configure environment
cp .env.example .env
# Edit .env with your local settings

# 3. Build and start
make build
make up

# 4. Run migrations
make migrate

# 5. Create superuser
make superuser

# 6. Open in browser
open http://localhost:8000
```

## Production Deployment

### 1. Server Setup (Ubuntu 22.04 / 24.04)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo apt install -y docker-compose-plugin

# Create project directory
sudo mkdir -p /opt/vtech
sudo chown $USER:$USER /opt/vtech

# Clone repository
git clone <repo> /opt/vtech

# Configure environment
cp /opt/vtech/.env.example /opt/vtech/.env
# Edit .env with production values (see Configuration below)
```

### 2. Configuration

| Variable | Description | Example |
|---|---|---|
| `SECRET_KEY` | Django secret key (generate with `openssl rand -hex 64`) | `openssl rand -hex 64` |
| `DJANGO_ENV` | Must be `production` | `production` |
| `DEBUG` | Must be `False` | `False` |
| `ALLOWED_HOSTS` | Comma-separated domains | `.vtech.com,123.45.67.89` |
| `DB_PASSWORD` | Strong random password | - |
| `REDIS_PASSWORD` | Strong random password | - |
| `RECAPTCHA_SITE_KEY` | From Google reCAPTCHA admin | - |
| `RECAPTCHA_SECRET_KEY` | From Google reCAPTCHA admin | - |

### 3. SSL Certificate (Let's Encrypt)

```bash
# Obtain certificate
docker compose run --rm certbot

# Auto-renewal (already set up via cron in backup container)
# Test renewal:
docker compose run --rm certbot renew --dry-run
```

### 4. Database

```bash
# Run migrations
docker compose exec django python manage.py migrate

# Create superuser
docker compose exec django python manage.py createsuperuser

# Backup database
docker compose exec postgres /app/deploy/scripts/backup.sh

# Restore from latest backup
docker compose exec postgres /app/deploy/scripts/restore.sh latest
```

### 5. Start Services

```bash
docker compose up -d
```

Verify health:
```bash
curl -f https://vtech.com/health/
docker compose ps
docker compose logs django --tail=50
```

## AWS Deployment

### Option A: AWS ECS with Fargate

```bash
# Prerequisites: AWS CLI configured, ECR repository created

# 1. Build and push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker build -t vtech .
docker tag vtech:latest <account>.dkr.ecr.us-east-1.amazonaws.com/vtech:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/vtech:latest

# 2. Deploy with CloudFormation
aws cloudformation deploy \
    --template-file deploy/aws/cloudformation.yml \
    --stack-name vtech-production \
    --capabilities CAPABILITY_NAMED_IAM \
    --parameter-overrides \
        DomainName=vtech.com \
        SSLArn=arn:aws:acm:us-east-1:...:certificate/...

# 3. Create RDS PostgreSQL and ElastiCache Redis (via CloudFormation)
```

### Option B: AWS EC2 with Docker Compose

```bash
# Launch Ubuntu EC2 instance (t3.medium minimum)
# SSH in and follow the "Server Setup" section above
# Use Route 53 or Cloudflare for DNS

# For SSL, use CloudFront or ALB with ACM certificate, or Certbot on the instance
```

## DigitalOcean Deployment

### Option A: App Platform (Managed)

```bash
# 1. Install doctl
snap install doctl
doctl auth init

# 2. Deploy
doctl app create --spec .do/app.yaml

# 3. Set environment variables in DO Dashboard
# The app.yaml automatically provisions PostgreSQL and Redis
```

### Option B: DigitalOcean Droplet

Follow the "Server Setup" section above. Use DO Load Balancer for SSL termination or Certbot directly on the droplet.

## Backup Strategy

The backup container runs daily at 3 AM (server time) via cron.

**What's backed up:**

- Full PostgreSQL dump (custom format with compression)
- SQL plain-text dump (compressed with gzip)
- Media files (synced to S3 if configured)

**Retention:**

- Local: 30 days (configurable via `RETENTION_DAYS`)
- S3: Lifecycle policy (configure in S3 console)

**Restore:**

```bash
# List available backups
ls -lh /backups/

# Restore specific backup
make restore file=/backups/vtech_20240101_030000.sql.gz

# Restore latest
make restore file=latest
```

**Cross-region backup (DR):**

Configure S3 cross-region replication on the backup bucket for disaster recovery.

## Monitoring

### Prometheus + Grafana (local monitoring stack)

```bash
make monitor-up
# Grafana: http://localhost:3000 (admin/admin)
```

### Sentry (error tracking)

Already configured in `prod.py`. Set `SENTRY_DSN` in `.env` to enable.

### Health Check Endpoint

```
GET /health/ → 200 OK
```

Add this to your load balancer or monitoring service.

### Log Aggregation

All services log to stdout (Docker). Logs are rotated: 10MB per file, 3 files max.

```bash
# View logs
docker compose logs -f django
docker compose logs -f nginx

# Export logs for analysis
docker compose logs --tail=1000 django > /tmp/django-logs.txt
```

## Logging Configuration

Django logging is configured in `VTech/settings/base.py` and overridden in `prod.py`:

| Logger | Level | Handler | File |
|---|---|---|---|
| `django` | WARNING (prod) | File + console | `logs/django.log` |
| `apps` | DEBUG | File + console | `logs/django.log` |
| Gunicorn access | INFO | File | `logs/gunicorn_access.log` |
| Gunicorn error | INFO | File | `logs/gunicorn_error.log` |
| Nginx access | - | File | Docker stdout |
| Nginx error | WARN | File | Docker stdout |

## Rollback Procedure

```bash
# 1. Roll back to previous Docker image
docker compose down django
docker compose pull django
docker compose up -d django

# 2. If database migration needs rollback:
docker compose exec django python manage.py migrate <app_name> <previous_migration>

# 3. Verify health
curl -f https://vtech.com/health/
```

## Security Checklist

- [ ] `SECRET_KEY` is a long random value, not checked into git
- [ ] `DEBUG = False` in production
- [ ] Database password is strong and unique
- [ ] Redis password is set
- [ ] SSL certificate is valid and auto-renewing
- [ ] S3 bucket is not publicly writable
- [ ] Sentry DSN is configured
- [ ] All OAuth credentials are production tokens
- [ ] Rate limiting is enabled
- [ ] `DJANGO_ENV=production`
- [ ] Host-level firewall (UFW) allows only 22, 80, 443
- [ ] Docker containers run as non-root user
- [ ] Logs are rotated and retained appropriately