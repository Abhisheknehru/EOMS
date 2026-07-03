# =============================================================================
# EOMS Makefile — Developer Convenience Commands
# =============================================================================
.PHONY: help dev prod down logs shell-backend shell-db migrate makemigrations \
        seed test lint format check build clean restart

COMPOSE      = docker compose
COMPOSE_PROD = docker compose -f docker-compose.prod.yml
BACKEND      = $(COMPOSE) exec backend
MANAGE       = $(BACKEND) python manage.py

# Default target
help: ## Show this help message
	@echo "EOMS Development Commands"
	@echo "========================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Docker ──────────────────────────────────────────────────────────────────

dev: ## Start all development services
	@echo "Starting EOMS development environment..."
	$(COMPOSE) up --build -d
	@echo "✅ Services started."
	@echo "   Frontend  → http://localhost:3000"
	@echo "   Backend   → http://localhost:8000"
	@echo "   API Docs  → http://localhost:8000/api/docs/"
	@echo "   Admin     → http://localhost:8000/admin/"
	@echo "   Flower    → http://localhost:5555"
	@echo "   pgAdmin   → http://localhost:5050"
	@echo "   MailHog   → http://localhost:8025"

prod: ## Start production services
	$(COMPOSE_PROD) up --build -d

down: ## Stop all services
	$(COMPOSE) down

down-v: ## Stop all services and remove volumes (DANGER: deletes DB data)
	$(COMPOSE) down -v

restart: ## Restart all services
	$(COMPOSE) restart

logs: ## Tail logs from all services
	$(COMPOSE) logs -f

logs-backend: ## Tail backend logs
	$(COMPOSE) logs -f backend

logs-worker: ## Tail celery worker logs
	$(COMPOSE) logs -f celery_worker

build: ## Rebuild all images
	$(COMPOSE) build --no-cache

# ── Django ───────────────────────────────────────────────────────────────────

migrate: ## Run database migrations
	$(MANAGE) migrate

makemigrations: ## Create new migrations
	$(MANAGE) makemigrations

seed: ## Create superuser from env vars
	$(MANAGE) createsuperuser \
		--noinput \
		--email $$DJANGO_SUPERUSER_EMAIL \
		|| true

seed-roles: ## Seed standard ALEF/Jasper roles
	$(MANAGE) python seed_roles.py

seed-demo: ## Seed standard demo database with managers, employees, and relationships
	$(MANAGE) python seed_demo.py


shell: ## Open Django shell
	$(MANAGE) shell

shell-backend: ## Open bash shell in backend container
	$(BACKEND) bash

shell-db: ## Open psql shell
	$(COMPOSE) exec db psql -U $${POSTGRES_USER:-eoms_user} -d $${POSTGRES_DB:-eoms_db}

collectstatic: ## Collect static files
	$(MANAGE) collectstatic --noinput

# ── Testing & Quality ─────────────────────────────────────────────────────────

test: ## Run backend tests
	$(BACKEND) python -m pytest --tb=short -q

test-verbose: ## Run backend tests with verbose output
	$(BACKEND) python -m pytest -v

lint: ## Lint backend (flake8 + mypy)
	$(BACKEND) flake8 .
	$(BACKEND) mypy .

format: ## Format backend code (black + isort)
	$(BACKEND) black .
	$(BACKEND) isort .

check: ## Run all checks without modifying files
	$(BACKEND) black --check .
	$(BACKEND) isort --check-only .
	$(BACKEND) flake8 .

# ── Frontend ─────────────────────────────────────────────────────────────────

frontend-install: ## Install frontend dependencies
	$(COMPOSE) exec frontend npm install

frontend-lint: ## Lint frontend
	$(COMPOSE) exec frontend npm run lint

frontend-format: ## Format frontend
	$(COMPOSE) exec frontend npm run format

# ── Cleanup ──────────────────────────────────────────────────────────────────

clean: ## Remove __pycache__ and .pyc files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
