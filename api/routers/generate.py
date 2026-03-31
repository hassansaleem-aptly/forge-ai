"""
api/routers/generate.py  –  POST /generate

Accepts a plain-English prompt and queues an async generation job.
Returns HTTP 202 immediately with a session_id the client can poll via
GET /sessions/{session_id}.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, BackgroundTasks

from models.schemas import GenerateRequest, GenerateResponse, SessionStatus
from services.session_store import session_store
from services.code_generator import CodeGeneratorService, ForgeAIError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("", response_model=GenerateResponse, status_code=202)
async def start_generation(
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
) -> GenerateResponse:
    """
    Queue a new code-generation job.

    Returns a `session_id` immediately (HTTP 202 Accepted).
    Poll `GET /sessions/{session_id}` to check progress and retrieve files.

    **Flow:**
    1. `POST /generate` → returns `session_id` with `status: pending`
    2. Poll `GET /sessions/{session_id}` until `status: done`
    3. Files are in the `files` array of the session response
    """
    session_id = session_store.create(
        prompt=request.prompt,
        model=request.model,
        step_mode=request.step_mode,
    )

    background_tasks.add_task(
        _run_generation,
        session_id=session_id,
        request=request,
    )

    return GenerateResponse(
        session_id=session_id,
        status=SessionStatus.PENDING,
        message=f"Generation queued. Poll /sessions/{session_id} for results.",
    )


# ── Background task ───────────────────────────────────────────────────────────

async def _run_generation(session_id: str, request: GenerateRequest) -> None:
    """Runs the ForgeAI pipeline in the background."""
    session_store.mark_running(session_id)

    service = CodeGeneratorService(
        ai_config={
            "model_name": request.model,
            "temperature": request.temperature,
            "provider": request.provider,
        }
    )

    try:
        files, token_stats = service.generate(
            prompt=request.prompt,
            step_mode=request.step_mode,
            context_files=request.context_files,
        )
        session_store.mark_done(session_id, files=files, token_stats=token_stats)
        logger.info(
            "ForgeAI session %s completed — %d files generated",
            session_id,
            len(files),
        )

    except ForgeAIError as exc:
        logger.error("ForgeAI session %s failed: %s", session_id, exc)
        session_store.mark_failed(session_id, error=str(exc))

    except Exception as exc:
        logger.exception("Unexpected error in ForgeAI session %s", session_id)
        session_store.mark_failed(session_id, error=f"Unexpected error: {exc}")
