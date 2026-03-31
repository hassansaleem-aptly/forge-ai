"""
services/redis_session_store.py  –  ForgeAI Redis-backed session store

A production-ready replacement for the default in-memory SessionStore.
Implements the exact same public interface — swap it in with zero
changes to any router or test.

How to swap in:
    # In api/app.py (or a FastAPI dependency):
    from services.redis_session_store import RedisSessionStore
    session_store = RedisSessionStore(redis_url=os.getenv("REDIS_URL", "redis://localhost:6379"))

Requirements:
    pip install redis

Session data is serialised to JSON and stored with an optional TTL
so old sessions are automatically expired by Redis.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from models.schemas import (
    GeneratedFile,
    SessionResponse,
    SessionStatus,
    StepMode,
    TokenStats,
)


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def _deserialize(raw: str) -> SessionResponse:
    """Deserialise a JSON string back into a SessionResponse."""
    data = json.loads(raw)
    # Pydantic v2 can parse from dict directly
    return SessionResponse(**data)


class RedisSessionStore:
    """
    Redis-backed ForgeAI session store.

    Drop-in replacement for the in-memory SessionStore.
    Same public interface: create / get / list_all / mark_* / delete.

    Parameters
    ----------
    redis_url : str
        Redis connection URL (e.g. "redis://localhost:6379/0").
    ttl_seconds : int
        How long sessions live in Redis before auto-expiry.
        Default: 24 hours.  Set to 0 to disable TTL.
    key_prefix : str
        Namespace prefix for all Redis keys.
    """

    def __init__(
        self,
        redis_url: str = "redis://localhost:6379/0",
        ttl_seconds: int = 86_400,
        key_prefix: str = "forgeai:session:",
    ):
        try:
            import redis
        except ImportError as e:
            raise ImportError(
                "The 'redis' package is required for RedisSessionStore. "
                "Install it with: pip install redis"
            ) from e

        self._redis = redis.from_url(redis_url, decode_responses=True)
        self._ttl   = ttl_seconds
        self._prefix = key_prefix

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def create(self, prompt: str, model: str, step_mode: StepMode) -> str:
        """Create a new session and persist it to Redis."""
        session_id = str(uuid.uuid4())
        now = _now_iso()
        data = {
            "session_id": session_id,
            "status":     SessionStatus.PENDING.value,
            "created_at": now,
            "updated_at": now,
            "prompt":     prompt,
            "model":      model,
            "step_mode":  step_mode.value if hasattr(step_mode, "value") else step_mode,
            "files":      [],
            "token_stats": None,
            "error":      None,
        }
        self._save(session_id, data)
        return session_id

    def get(self, session_id: str) -> Optional[SessionResponse]:
        """Return a session by ID, or None if not found / expired."""
        raw = self._redis.get(self._key(session_id))
        if raw is None:
            return None
        return _deserialize(raw)

    def list_all(self) -> List[SessionResponse]:
        """Return all sessions (expensive on large datasets — use pagination in prod)."""
        keys = self._redis.keys(f"{self._prefix}*")
        sessions = []
        for key in keys:
            raw = self._redis.get(key)
            if raw:
                try:
                    sessions.append(_deserialize(raw))
                except Exception:
                    pass
        return sessions

    # ── Status transitions ────────────────────────────────────────────────────

    def mark_running(self, session_id: str) -> None:
        self._update(session_id, status=SessionStatus.RUNNING.value)

    def mark_done(
        self,
        session_id: str,
        files: List[GeneratedFile],
        token_stats: Optional[TokenStats] = None,
    ) -> None:
        self._update(
            session_id,
            status=SessionStatus.DONE.value,
            files=[f.model_dump() for f in files],
            token_stats=token_stats.model_dump() if token_stats else None,
        )

    def mark_failed(self, session_id: str, error: str) -> None:
        self._update(session_id, status=SessionStatus.FAILED.value, error=error)

    def delete(self, session_id: str) -> bool:
        deleted = self._redis.delete(self._key(session_id))
        return bool(deleted)

    # ── Internal ──────────────────────────────────────────────────────────────

    def _key(self, session_id: str) -> str:
        return f"{self._prefix}{session_id}"

    def _save(self, session_id: str, data: dict) -> None:
        serialised = json.dumps(data, default=str)
        key = self._key(session_id)
        if self._ttl > 0:
            self._redis.setex(key, self._ttl, serialised)
        else:
            self._redis.set(key, serialised)

    def _update(self, session_id: str, **kwargs) -> None:
        raw = self._redis.get(self._key(session_id))
        if raw is None:
            raise KeyError(f"ForgeAI session '{session_id}' not found in Redis")
        data = json.loads(raw)
        data.update(kwargs)
        data["updated_at"] = _now_iso()
        self._save(session_id, data)
