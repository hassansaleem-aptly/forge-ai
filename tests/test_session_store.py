"""
tests/test_session_store.py  –  ForgeAI session store unit tests

All tests use a fresh SessionStore instance — no shared state between tests.
Zero LLM calls, zero network, zero filesystem access.
"""

from __future__ import annotations

import pytest
from models.schemas import GeneratedFile, SessionStatus, StepMode, TokenStats
from services.session_store import SessionStore


@pytest.fixture
def store() -> SessionStore:
    """Return a fresh, empty SessionStore for each test."""
    return SessionStore()


class TestCreate:

    def test_returns_string_id(self, store):
        sid = store.create("Build a todo app", "gpt-4-turbo", StepMode.DEFAULT)
        assert isinstance(sid, str) and len(sid) > 0

    def test_new_session_is_pending(self, store):
        sid = store.create("Build X", "gpt-4-turbo", StepMode.DEFAULT)
        assert store.get(sid).status == SessionStatus.PENDING

    def test_stores_prompt_and_model(self, store):
        sid = store.create("Build X", "gpt-4o", StepMode.LITE)
        session = store.get(sid)
        assert session.prompt == "Build X"
        assert session.model  == "gpt-4o"

    def test_two_sessions_have_different_ids(self, store):
        sid1 = store.create("A", "gpt-4-turbo", StepMode.DEFAULT)
        sid2 = store.create("B", "gpt-4-turbo", StepMode.DEFAULT)
        assert sid1 != sid2


class TestGet:

    def test_get_nonexistent_returns_none(self, store):
        assert store.get("does-not-exist") is None

    def test_get_existing_returns_session_response(self, store):
        sid = store.create("Build X", "gpt-4-turbo", StepMode.DEFAULT)
        session = store.get(sid)
        assert session is not None
        assert session.session_id == sid


class TestStatusTransitions:

    def test_mark_running(self, store):
        sid = store.create("Build X", "gpt-4-turbo", StepMode.DEFAULT)
        store.mark_running(sid)
        assert store.get(sid).status == SessionStatus.RUNNING

    def test_mark_done_attaches_files(self, store):
        sid   = store.create("Build X", "gpt-4-turbo", StepMode.DEFAULT)
        files = [GeneratedFile(filename="main.py", content="print('hi')", language="python")]
        stats = TokenStats(total_tokens=500, estimated_cost_usd=0.005)
        store.mark_done(sid, files=files, token_stats=stats)

        session = store.get(sid)
        assert session.status               == SessionStatus.DONE
        assert session.files[0].filename    == "main.py"
        assert session.token_stats.total_tokens == 500

    def test_mark_failed_stores_error(self, store):
        sid = store.create("Build X", "gpt-4-turbo", StepMode.DEFAULT)
        store.mark_failed(sid, error="LLM timeout")
        session = store.get(sid)
        assert session.status == SessionStatus.FAILED
        assert session.error  == "LLM timeout"

    def test_updated_at_advances_on_update(self, store):
        sid        = store.create("Build X", "gpt-4-turbo", StepMode.DEFAULT)
        created_at = store.get(sid).updated_at
        store.mark_running(sid)
        updated_at = store.get(sid).updated_at
        assert updated_at >= created_at


class TestDelete:

    def test_delete_existing_returns_true(self, store):
        sid = store.create("Build X", "gpt-4-turbo", StepMode.DEFAULT)
        assert store.delete(sid) is True
        assert store.get(sid) is None

    def test_delete_nonexistent_returns_false(self, store):
        assert store.delete("ghost-session-id") is False


class TestListAll:

    def test_empty_store_returns_empty_list(self, store):
        assert store.list_all() == []

    def test_returns_all_sessions(self, store):
        store.create("A", "gpt-4-turbo", StepMode.DEFAULT)
        store.create("B", "gpt-4o",      StepMode.LITE)
        assert len(store.list_all()) == 2


class TestInternalUpdate:

    def test_update_unknown_session_raises_key_error(self, store):
        with pytest.raises(KeyError, match="not found"):
            store._update("ghost-id", status=SessionStatus.RUNNING)
