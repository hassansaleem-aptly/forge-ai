"""
services/session_store.py  –  ForgeAI in-memory session store

Tracks every generation and improvement job.

Design decisions:
- In production, swap this class for a Redis or PostgreSQL-backed
  implementation — the public interface (create / get / mark_* / delete)
  is intentionally small so the swap is painless.
- All access goes through helper methods — never mutate _sessions directly.
- No external dependencies — makes unit tests instant and side-effect free.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Dict, Optional

from models.schemas import (
    GeneratedFile,
    SessionResponse,
    SessionStatus,
    StepMode,
    TokenStats,
)


def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


class SessionStore:
    """
    Thread-safe (single-process) in-memory store for ForgeAI sessions.

    Each session maps directly to a SessionResponse.  Status transitions:
        PENDING → RUNNING → DONE
                          → FAILED
    """

    def __init__(self):
        self._sessions: Dict[str, dict] = {}

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def create(self, prompt: str, model: str, step_mode: StepMode) -> str:
        """Create a new ForgeAI session and return its ID."""
        session_id = str(uuid.uuid4())
        now = _now()
        self._sessions[session_id] = {
            "session_id": session_id,
            "status":     SessionStatus.PENDING,
            "created_at": now,
            "updated_at": now,
            "prompt":     prompt,
            "model":      model,
            "step_mode":  step_mode,
            "files":      [],
            "token_stats": None,
            "error":      None,
        }
        return session_id

    def get(self, session_id: str) -> Optional[SessionResponse]:
        """Return a session by ID, or None if not found."""
        data = self._sessions.get(session_id)
        if data is None:
            return None
        return SessionResponse(**data)

    def list_all(self) -> list[SessionResponse]:
        """Return all sessions as SessionResponse objects."""
        return [SessionResponse(**d) for d in self._sessions.values()]

    # ── Status transitions ────────────────────────────────────────────────────

    def mark_running(self, session_id: str) -> None:
        """Transition a session from PENDING to RUNNING."""
        self._update(session_id, status=SessionStatus.RUNNING)

    def mark_done(
        self,
        session_id: str,
        files: list[GeneratedFile],
        token_stats: Optional[TokenStats] = None,
    ) -> None:
        """Transition a session to DONE and attach generated files."""
        self._update(
            session_id,
            status=SessionStatus.DONE,
            files=files,
            token_stats=token_stats,
        )

    def mark_failed(self, session_id: str, error: str) -> None:
        """Transition a session to FAILED and record the error message."""
        self._update(session_id, status=SessionStatus.FAILED, error=error)

    def delete(self, session_id: str) -> bool:
        """Delete a session. Returns True if deleted, False if not found."""
        if session_id not in self._sessions:
            return False
        del self._sessions[session_id]
        return True

    # ── Internal ──────────────────────────────────────────────────────────────

    def _update(self, session_id: str, **kwargs) -> None:
        if session_id not in self._sessions:
            raise KeyError(f"ForgeAI session '{session_id}' not found")
        self._sessions[session_id].update(kwargs)
        self._sessions[session_id]["updated_at"] = _now()


# ── Module-level singleton ────────────────────────────────────────────────────
# Routers import this directly.  In production, replace with a
# dependency-injected, Redis-backed store via FastAPI Depends().
session_store = SessionStore()
