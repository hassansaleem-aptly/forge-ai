"""
api/routers/models.py  –  GET /models

Lists all LLM models available in ForgeAI along with their
pricing, provider, context window, and recommended use case.

No authentication required — this is a public discovery endpoint.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

from typing import List

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


# ── Schema ────────────────────────────────────────────────────────────────────

class ModelInfo(BaseModel):
    id:                    str
    provider:              str
    context_window_tokens: int
    input_cost_per_1k:     float   # USD
    output_cost_per_1k:    float   # USD
    recommended_for:       str
    available:             bool = True


# ── Static model catalogue ────────────────────────────────────────────────────

_MODELS: List[ModelInfo] = [
    # OpenAI
    ModelInfo(
        id="gpt-4-turbo",
        provider="openai",
        context_window_tokens=128_000,
        input_cost_per_1k=0.01,
        output_cost_per_1k=0.03,
        recommended_for="Complex, multi-file project generation",
    ),
    ModelInfo(
        id="gpt-4o",
        provider="openai",
        context_window_tokens=128_000,
        input_cost_per_1k=0.005,
        output_cost_per_1k=0.015,
        recommended_for="Best balance of speed, quality, and cost",
    ),
    ModelInfo(
        id="gpt-4o-mini",
        provider="openai",
        context_window_tokens=128_000,
        input_cost_per_1k=0.00015,
        output_cost_per_1k=0.0006,
        recommended_for="Fast iteration and simple generation tasks",
    ),
    ModelInfo(
        id="gpt-3.5-turbo",
        provider="openai",
        context_window_tokens=16_385,
        input_cost_per_1k=0.001,
        output_cost_per_1k=0.002,
        recommended_for="Budget-conscious generation of small files",
    ),
    # Anthropic
    ModelInfo(
        id="claude-3-opus",
        provider="anthropic",
        context_window_tokens=200_000,
        input_cost_per_1k=0.015,
        output_cost_per_1k=0.075,
        recommended_for="Highest-quality generation for critical projects",
    ),
    ModelInfo(
        id="claude-3-sonnet",
        provider="anthropic",
        context_window_tokens=200_000,
        input_cost_per_1k=0.003,
        output_cost_per_1k=0.015,
        recommended_for="Strong quality at a reasonable price point",
    ),
    ModelInfo(
        id="claude-3-haiku",
        provider="anthropic",
        context_window_tokens=200_000,
        input_cost_per_1k=0.00025,
        output_cost_per_1k=0.00125,
        recommended_for="Fastest Anthropic model for lightweight tasks",
    ),
]

_MODEL_INDEX = {m.id: m for m in _MODELS}


# ── Routes ────────────────────────────────────────────────────────────────────

@router.get("", response_model=List[ModelInfo])
async def list_models() -> List[ModelInfo]:
    """
    List all LLM models supported by ForgeAI.

    Returns pricing, context window size, provider, and a recommended
    use case for each model to help you choose the right one.
    """
    return _MODELS


@router.get("/{model_id}", response_model=ModelInfo)
async def get_model(model_id: str):
    """
    Get details for a specific model by ID.

    Returns a 404 if the model is not found in the ForgeAI catalogue.
    """
    from fastapi import HTTPException

    model = _MODEL_INDEX.get(model_id)
    if model is None:
        raise HTTPException(
            status_code=404,
            detail=f"Model '{model_id}' not found. Call GET /models for the full list.",
        )
    return model
