.PHONY: help build up down restart logs test migrate shell collectstatic backup restore deploy-aws deploy-do

.DEFAULT_GOAL := help

DC := docker compose
MANAGE := python manage.py

help:
	@echo "VTech Deployment Commands"
	@echo "=========================="
	@echo ""
	@echo "Development:"
	@echo "  make build          Build Docker images"
	@echo "  make up             Start all services (detached)"
	@echo "  make down           Stop all services"
	@echo "  make restart        Restart all services"
	@echo "  make logs           Tail logs from all services"
	@echo "  make logs-django    Tail Django logs"
	@echo "  make shell          Open Django shell in container"
	@echo "  make dbshell        Open PostgreSQL shell"
	@echo ""
	@echo "Testing:"
	@echo "  make test           Run tests"
	@echo "  make test-coverage  Run tests with coverage"
	@echo "  make lint           Run Ruff linter"
	@echo ""
	@echo "Management:"
	@echo "  make migrate        Run database migrations"
	@echo "  make migrations     Create new migrations"
	@echo "  make collectstatic  Collect static files"
	@echo "  make superuser      Create Django superuser"
	@echo ""
	@echo "Backup & Restore:"
	@echo "  make backup         Create database backup"
	@echo "  make restore        Restore from backup (file=latest)"
	@echo ""
	@echo "Deploy:"
	@echo "  make deploy-aws     Deploy to AWS (requires aws-vault)"
	@echo "  make deploy-do      Deploy to DigitalOcean (requires doctl)"
	@echo "  make ssl            Obtain/renew SSL certificates"
	@echo ""
	@echo "Monitoring:"
	@echo "  make monitor-up     Start monitoring stack (Prometheus + Grafana)"
	@echo "  make monitor-down   Stop monitoring stack"

build:
	$(DC) build

up:
	$(DC) up -d

down:
	$(DC) down

restart: down up

logs:
	$(DC) logs -f

logs-django:
	$(DC) logs -f django

shell:
	$(DC) exec django $(MANAGE) shell

dbshell:
	$(DC) exec postgres psql -U $(DB_USER) -d $(DB_NAME)

# Testing
test:
	$(MANAGE) test apps.accounts tests --settings=VTech.settings.test --verbosity=2

test-coverage:
	coverage run $(MANAGE) test apps.accounts tests --settings=VTech.settings.test --verbosity=2
	coverage report -m

lint:
	ruff check . --ignore=E501,W291

# Management
migrate:
	$(DC) exec django $(MANAGE) migrate

migrations:
	$(DC) exec django $(MANAGE) makemigrations

collectstatic:
	$(DC) exec django $(MANAGE) collectstatic --noinput

superuser:
	$(DC) exec django $(MANAGE) createsuperuser

# Backup
backup:
	$(DC) exec postgres /app/deploy/scripts/backup.sh

restore:
	$(DC) exec -T postgres /app/deploy/scripts/restore.sh $(file)

# SSL
ssl:
	$(DC) run --rm certbot

# Deployment
deploy-aws:
	@echo "Deploying to AWS ECS..."
	aws ecs update-service --cluster vtech-cluster --service vtech-service --force-new-deployment

deploy-do:
	@echo "Deploying to DigitalOcean App Platform..."
	doctl app update $(DO_APP_ID) --spec .do/app.yaml

# Monitoring
monitor-up:
	$(DC) -f docker-compose.yml -f docker-compose.monitor.yml up -d

monitor-down:
	$(DC) -f docker-compose.yml -f docker-compose.monitor.yml down