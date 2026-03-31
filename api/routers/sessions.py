"""
api/routers/sessions.py  –  GET / DELETE /sessions

Poll for job results, list all active sessions, or clean up completed ones.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from models.schemas import SessionResponse
from services.session_store import session_store

router = APIRouter()


@router.get("", response_model=list[SessionResponse])
async def list_sessions() -> list[SessionResponse]:
    """
    List all ForgeAI sessions, most recent first.

    Useful for dashboards or debugging — returns every session currently
    held in memory regardless of status.
    """
    return sorted(
        session_store.list_all(),
        key=lambda s: s.created_at,
        reverse=True,
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str) -> SessionResponse:
    """
    Fetch a single session by ID.

    **Status lifecycle:**
    - `pending`  → job is queued, not yet started
    - `running`  → ForgeAI is actively generating
    - `done`     → `files` array is populated and ready to use
    - `failed`   → `error` field contains the failure reason
    """
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(
            status_code=404,
            detail=f"Session '{session_id}' not found.",
        )
    return session


@router.delete("/{session_id}", status_code=204)
async def delete_session(session_id: str) -> None:
    """
    Remove a session and its generated files from memory.

    This is a permanent delete — the generated files cannot be recovered
    after this call.
    """
    if not session_store.delete(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session '{session_id}' not found.",
        )
