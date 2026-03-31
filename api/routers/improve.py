"""
api/routers/improve.py  –  POST /improve

Takes an existing session's generated files and a natural-language
improvement instruction.  Runs the ForgeAI improve pipeline and updates
the session with the patched file contents.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, BackgroundTasks, HTTPException

from models.schemas import ImproveRequest, ImproveResponse, SessionStatus
from services.session_store import session_store
from services.code_generator import CodeGeneratorService, ForgeAIError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("", response_model=ImproveResponse, status_code=202)
async def start_improvement(
    request: ImproveRequest,
    background_tasks: BackgroundTasks,
) -> ImproveResponse:
    """
    Queue an improvement job on an existing session's files.

    The session must have `status: done` before it can be improved.
    On success, the session's `files` array is updated in-place.
    """
    session = session_store.get(request.session_id)
    if session is None:
        raise HTTPException(
            status_code=404,
            detail=f"Session '{request.session_id}' not found.",
        )
    if session.status != SessionStatus.DONE:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Session is not ready for improvement "
                f"(current status: {session.status}). "
                "Wait for status: done before improving."
            ),
        )

    background_tasks.add_task(_run_improvement, request=request)

    return ImproveResponse(
        session_id=request.session_id,
        status=SessionStatus.RUNNING,
    )


# ── Background task ───────────────────────────────────────────────────────────

async def _run_improvement(request: ImproveRequest) -> None:
    """Runs the ForgeAI improve pipeline in the background."""
    session_store.mark_running(request.session_id)
    session = session_store.get(request.session_id)

    # Convert stored GeneratedFile list → plain dict for the service layer
    existing_files = {f.filename: f.content for f in session.files}

    service = CodeGeneratorService(
        ai_config={
            "model_name": request.model,
            "temperature": request.temperature,
        }
    )

    try:
        files, token_stats, changed = service.improve(
            instruction=request.instruction,
            existing_files=existing_files,
            diff_timeout=request.diff_timeout,
        )
        session_store.mark_done(
            request.session_id, files=files, token_stats=token_stats
        )
        logger.info(
            "ForgeAI improvement done for session %s — %d file(s) changed",
            request.session_id,
            len(changed),
        )

    except ForgeAIError as exc:
        logger.error(
            "ForgeAI improvement failed for session %s: %s",
            request.session_id,
            exc,
        )
        session_store.mark_failed(request.session_id, error=str(exc))

    except Exception as exc:
        logger.exception(
            "Unexpected error during ForgeAI improvement for session %s",
            request.session_id,
        )
        session_store.mark_failed(
            request.session_id, error=f"Unexpected error: {exc}"
        )
