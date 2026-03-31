"""
models/schemas.py  –  ForgeAI Pydantic request / response models

All API contracts live here.  Keep them thin — no business logic.
Import from this module everywhere; never define ad-hoc dicts in routers.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


# ── Enums ─────────────────────────────────────────────────────────────────────

class ModelProvider(str, Enum):
    OPENAI    = "openai"
    ANTHROPIC = "anthropic"
    AZURE     = "azure"
    LOCAL     = "local"


class StepMode(str, Enum):
    DEFAULT   = "default"     # generate → entrypoint → execute
    LITE      = "lite"        # generate only (no execution)
    CLARIFY   = "clarify"     # ask clarifying questions first, then generate
    SELF_HEAL = "self_heal"   # run + auto-patch code on execution failure


class SessionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE    = "done"
    FAILED  = "failed"


# ── Requests ──────────────────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    """Start a new ForgeAI code-generation job from a plain-English description."""

    prompt: str = Field(
        ...,
        min_length=10,
        description="Describe what you want ForgeAI to build.",
        examples=["Build a FastAPI REST API with SQLite and JWT authentication."],
    )
    model: str = Field(
        "gpt-4-turbo",
        description="LLM model identifier (e.g. gpt-4-turbo, claude-3-sonnet).",
    )
    temperature: float = Field(0.1, ge=0.0, le=2.0)
    step_mode: StepMode = StepMode.DEFAULT
    provider: ModelProvider = ModelProvider.OPENAI

    # Optional extras
    context_files: Optional[Dict[str, str]] = Field(
        None,
        description="Seed files to include as context (filename → content).",
    )
    preprompt_overrides: Optional[Dict[str, str]] = Field(
        None,
        description="Override any named preprompt (e.g. 'philosophy', 'generate').",
    )

    @field_validator("prompt")
    @classmethod
    def prompt_must_have_content(cls, v: str) -> str:
        if v.strip() == "":
            raise ValueError("prompt must contain non-whitespace content")
        return v.strip()


class ImproveRequest(BaseModel):
    """Improve an existing ForgeAI session's files with a natural-language instruction."""

    session_id: str = Field(
        ...,
        description="ID of the session whose files should be improved.",
    )
    instruction: str = Field(
        ...,
        min_length=5,
        description="What should be changed or added?",
        examples=["Add rate limiting and request validation to all endpoints."],
    )
    model: str = Field("gpt-4-turbo")
    temperature: float = Field(0.1, ge=0.0, le=2.0)
    diff_timeout: int = Field(3, ge=1, le=30)


# ── Responses ─────────────────────────────────────────────────────────────────

class GeneratedFile(BaseModel):
    """A single file produced by ForgeAI."""

    filename: str
    content: str
    language: str = ""       # e.g. "python", "typescript" — inferred by service
    line_count: int = 0


class TokenStats(BaseModel):
    """Token usage and estimated cost for a ForgeAI job."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0


class SessionResponse(BaseModel):
    """Full state of a ForgeAI generation session."""

    session_id: str
    status: SessionStatus
    created_at: datetime
    updated_at: datetime
    prompt: str
    model: str
    step_mode: StepMode
    files: List[GeneratedFile] = []
    token_stats: Optional[TokenStats] = None
    error: Optional[str] = None


class GenerateResponse(BaseModel):
    """Immediate response returned when a generation job is queued."""

    session_id: str
    status: SessionStatus
    message: str
    files: List[GeneratedFile] = []
    token_stats: Optional[TokenStats] = None


class ImproveResponse(BaseModel):
    """Immediate response returned when an improvement job is queued."""

    session_id: str
    status: SessionStatus
    changed_files: List[str] = []
    files: List[GeneratedFile] = []
    token_stats: Optional[TokenStats] = None


class HealthResponse(BaseModel):
    """ForgeAI service health and configuration status."""

    status: str = "ok"
    version: str
    providers_available: List[str] = []
