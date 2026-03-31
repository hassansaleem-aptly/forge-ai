# =============================================================
# ForgeAI — Production Dockerfile
# Author: Hassan Saleem (github.com/hassansaleem-aptly)
# =============================================================
# Multi-stage build:
#   Stage 1 (builder) — install dependencies with Poetry
#   Stage 2 (runtime) — lean image, no build tools
# =============================================================

# ── Stage 1: Builder ──────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app

# Install Poetry
RUN pip install --no-cache-dir poetry==1.8.2

# Copy only dependency files first (better layer caching)
COPY pyproject.toml poetry.lock* ./

# Install runtime deps only (no dev group) into a local venv
RUN poetry config virtualenvs.in-project true \
 && poetry install --only main --no-root --no-interaction --no-ansi


# ── Stage 2: Runtime ──────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL maintainer="Hassan Saleem <github.com/hassansaleem-aptly>"
LABEL description="ForgeAI — AI-powered code generation & improvement engine"
LABEL version="2.0.0"

WORKDIR /app

# Copy the virtualenv from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application source
COPY api/         api/
COPY models/      models/
COPY services/    services/
COPY utils/       utils/
COPY cli.py       cli.py
COPY __init__.py  __init__.py

# Activate the venv by prepending it to PATH
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FORGEAI_HOST=0.0.0.0 \
    FORGEAI_PORT=8000

EXPOSE 8000

# Health check — hits /health every 30s
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

# Default: launch the API server
CMD ["uvicorn", "api.app:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1", \
     "--log-level", "info"]
