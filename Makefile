# =============================================================
# ForgeAI — Makefile
# Author: Hassan Saleem (github.com/hassansaleem-aptly)
# =============================================================

.DEFAULT_GOAL := help

# ── Colours ───────────────────────────────────────────────────
CYAN  := \033[36m
RESET := \033[0m

.PHONY: help install install-dev lint format typecheck test test-cov \
        serve docker-build docker-up docker-down clean pre-commit docs

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "$(CYAN)%-22s$(RESET) %s\n", $$1, $$2}'

# ── Install ───────────────────────────────────────────────────
install: ## Install runtime dependencies with Poetry
	poetry install --only main

install-dev: ## Install all dependencies including dev + docs
	poetry install
	poetry run pre-commit install

# ── Code quality ──────────────────────────────────────────────
lint: ## Run ruff linter
	poetry run ruff check .

format: ## Auto-format with black + ruff import sorting
	poetry run black .
	poetry run ruff check --fix .

typecheck: ## Run mypy type checker
	poetry run mypy api/ models/ services/ utils/ cli.py

# ── Tests ─────────────────────────────────────────────────────
test: ## Run unit tests (no LLM calls, completes in <2s)
	poetry run pytest tests/ -v --tb=short

test-cov: ## Run tests with coverage report
	poetry run pytest tests/ --cov=. --cov-report=term-missing --cov-report=html

test-api: ## Run only API integration tests
	poetry run pytest tests/test_api.py -v --tb=short

test-watch: ## Re-run tests on file changes (requires pytest-watch)
	poetry run ptw tests/ -- -v

# ── Dev server ────────────────────────────────────────────────
serve: ## Start ForgeAI API in dev mode (hot reload)
	poetry run uvicorn api.app:app --host 0.0.0.0 --port 8000 --reload

serve-prod: ## Start ForgeAI API in production mode (4 workers)
	poetry run uvicorn api.app:app --host 0.0.0.0 --port 8000 --workers 4

# ── Docker ────────────────────────────────────────────────────
docker-build: ## Build the ForgeAI Docker image
	docker build -t forge-ai:latest .

docker-up: ## Start all services with docker-compose
	docker compose up --build

docker-up-monitoring: ## Start all services including Prometheus + Grafana
	docker compose --profile monitoring up --build

docker-down: ## Stop and remove all containers
	docker compose down

docker-logs: ## Follow API container logs
	docker compose logs -f api

# ── Cleanup ───────────────────────────────────────────────────
clean: ## Remove build artifacts, caches, and coverage reports
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null; true
	find . -type f -name "*.pyc" -delete 2>/dev/null; true
	rm -rf dist/ build/ *.egg-info .pytest_cache .coverage htmlcov/ .mypy_cache .ruff_cache

# ── Pre-commit ────────────────────────────────────────────────
pre-commit: ## Run pre-commit hooks on all files
	poetry run pre-commit run --all-files

# ── Docs ──────────────────────────────────────────────────────
docs: ## Build Sphinx documentation
	poetry run sphinx-build -b html docs/source docs/_build/html

docs-serve: ## Serve docs with auto-rebuild
	poetry run sphinx-autobuild docs/source docs/_build/html
