"""
api/routers/health.py  –  GET /health

Simple liveness check. Also reports which AI providers are configured
based on environment variables — useful for deployment verification.
"""

from __future__ import annotations

import os

from fastapi import APIRouter

from models.schemas import HealthResponse

router = APIRouter()

# Detect which providers are configured at startup
_PROVIDERS: list[str] = []
if os.getenv("OPENAI_API_KEY"):
    _PROVIDERS.append("openai")
if os.getenv("ANTHROPIC_API_KEY"):
    _PROVIDERS.append("anthropic")
if os.getenv("AZURE_OPENAI_API_KEY"):
    _PROVIDERS.append("azure")
if os.getenv("LOCAL_MODEL"):
    _PROVIDERS.append("local")


@router.get("", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Returns HTTP 200 with the ForgeAI version and configured AI providers.

    Use this endpoint to verify the service is running and at least one
    provider is available before submitting generation jobs.
    """
    return HealthResponse(
        status="ok",
        version="2.0.0",
        providers_available=_PROVIDERS,
    )
