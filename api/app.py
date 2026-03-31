"""
api/app.py  –  ForgeAI REST API (FastAPI)

Exposes ForgeAI generation/improve capabilities over HTTP so the engine
can be called from a web UI, CI pipeline, or any third-party integration.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routers import generate, health, improve, sessions, models
from api.middleware import RequestIDMiddleware, TimingMiddleware

logger = logging.getLogger(__name__)

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="ForgeAI API",
    description=(
        "ForgeAI — AI-powered code generation & improvement engine. "
        "Describe what you want to build; ForgeAI writes, runs, and iterates on it."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow any origin in dev — restrict via environment variables in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(TimingMiddleware)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(health.router,   prefix="/health",   tags=["Health"])
app.include_router(generate.router, prefix="/generate", tags=["Generate"])
app.include_router(improve.router,  prefix="/improve",  tags=["Improve"])
app.include_router(sessions.router, prefix="/sessions", tags=["Sessions"])
app.include_router(models.router,   prefix="/models",   tags=["Models"])


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": type(exc).__name__},
    )
