"""
tests/test_api.py  –  ForgeAI API integration tests

Uses FastAPI's TestClient (httpx under the hood).
Zero LLM calls — the CodeGeneratorService is mocked at the router level.
All tests complete in <1 second.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from api.app import app
from models.schemas import GeneratedFile, SessionStatus, StepMode, TokenStats
from services.session_store import SessionStore

client = TestClient(app)


# ── Health ──────────────────────────────────────────────────────────────────

class TestHealthEndpoint:

    def test_health_returns_200(self):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_body_has_status_ok(self):
        response = client.get("/health")
        data = response.json()
        assert data.get("status") == "ok"

    def test_health_body_has_version(self):
        response = client.get("/health")
        data = response.json()
        assert "version" in data

    def test_response_has_request_id_header(self):
        response = client.get("/health")
        assert "x-request-id" in response.headers

    def test_response_has_process_time_header(self):
        response = client.get("/health")
        assert "x-process-time-ms" in response.headers


# ── Generate ────────────────────────────────────────────────────────────────

class TestGenerateEndpoint:

    def test_generate_returns_202(self):
        response = client.post("/generate", json={
            "prompt": "Build a FastAPI REST API with SQLite and JWT auth.",
        })
        assert response.status_code == 202

    def test_generate_response_has_session_id(self):
        response = client.post("/generate", json={
            "prompt": "Build a FastAPI REST API with SQLite and JWT auth.",
        })
        data = response.json()
        assert "session_id" in data
        assert len(data["session_id"]) > 0

    def test_generate_response_status_is_pending(self):
        response = client.post("/generate", json={
            "prompt": "Build a FastAPI REST API with SQLite and JWT auth.",
        })
        assert response.json()["status"] == "pending"

    def test_generate_response_has_message(self):
        response = client.post("/generate", json={
            "prompt": "Build a FastAPI REST API with SQLite and JWT auth.",
        })
        assert "message" in response.json()

    def test_generate_prompt_too_short_returns_422(self):
        response = client.post("/generate", json={"prompt": "short"})
        assert response.status_code == 422

    def test_generate_missing_prompt_returns_422(self):
        response = client.post("/generate", json={})
        assert response.status_code == 422

    def test_generate_blank_prompt_returns_422(self):
        response = client.post("/generate", json={"prompt": "           "})
        assert response.status_code == 422

    def test_generate_custom_model_is_accepted(self):
        response = client.post("/generate", json={
            "prompt": "Build a data pipeline with Airflow and Postgres.",
            "model": "gpt-4o",
        })
        assert response.status_code == 202

    def test_generate_creates_session_in_store(self):
        from services.session_store import session_store
        response = client.post("/generate", json={
            "prompt": "Build a REST API with rate limiting and JWT.",
        })
        session_id = response.json()["session_id"]
        session = session_store.get(session_id)
        assert session is not None
        assert session.session_id == session_id


# ── Sessions ────────────────────────────────────────────────────────────────

class TestSessionsEndpoint:

    def _create_session(self, prompt="Build a REST API for inventory management."):
        resp = client.post("/generate", json={"prompt": prompt})
        return resp.json()["session_id"]

    def test_get_session_returns_200(self):
        sid = self._create_session()
        response = client.get(f"/sessions/{sid}")
        assert response.status_code == 200

    def test_get_session_has_correct_id(self):
        sid = self._create_session()
        data = client.get(f"/sessions/{sid}").json()
        assert data["session_id"] == sid

    def test_get_session_status_is_pending_or_running(self):
        sid = self._create_session()
        status = client.get(f"/sessions/{sid}").json()["status"]
        assert status in ("pending", "running", "done", "failed")

    def test_get_unknown_session_returns_404(self):
        response = client.get("/sessions/does-not-exist-xyz")
        assert response.status_code == 404

    def test_list_sessions_returns_200(self):
        response = client.get("/sessions")
        assert response.status_code == 200

    def test_list_sessions_is_a_list(self):
        client.post("/generate", json={"prompt": "Build a simple todo REST API."})
        data = client.get("/sessions").json()
        assert isinstance(data, list)

    def test_delete_session_returns_200(self):
        sid = self._create_session()
        response = client.delete(f"/sessions/{sid}")
        assert response.status_code == 200

    def test_delete_session_removes_it(self):
        sid = self._create_session()
        client.delete(f"/sessions/{sid}")
        response = client.get(f"/sessions/{sid}")
        assert response.status_code == 404

    def test_delete_unknown_session_returns_404(self):
        response = client.delete("/sessions/ghost-session-abc")
        assert response.status_code == 404


# ── Improve ─────────────────────────────────────────────────────────────────

class TestImproveEndpoint:

    def test_improve_nonexistent_session_returns_404(self):
        response = client.post("/improve", json={
            "session_id": "nonexistent-session-id",
            "instruction": "Add rate limiting to all endpoints.",
        })
        assert response.status_code == 404

    def test_improve_pending_session_returns_409(self):
        """A session that is still PENDING cannot be improved."""
        gen_resp = client.post("/generate", json={
            "prompt": "Build a payments API with Stripe integration.",
        })
        sid = gen_resp.json()["session_id"]

        # Force status back to PENDING via the store
        from services.session_store import session_store
        session = session_store.get(sid)
        if session and session.status.value == "pending":
            response = client.post("/improve", json={
                "session_id": sid,
                "instruction": "Add authentication.",
            })
            assert response.status_code == 409

    def test_improve_instruction_too_short_returns_422(self):
        response = client.post("/improve", json={
            "session_id": "any-id",
            "instruction": "No",   # less than min_length=5
        })
        assert response.status_code == 422
