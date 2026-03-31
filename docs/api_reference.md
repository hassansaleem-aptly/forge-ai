# ForgeAI REST API Reference

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)
> **Base URL:** `http://localhost:8000`
> **Interactive docs:** `http://localhost:8000/docs`

---

## Authentication

ForgeAI v2.0 does not enforce API key authentication by default.
To add authentication, implement an `APIKeyMiddleware` — see the Production Checklist in README.

---

## Standard Response Headers

Every response includes:

| Header | Description |
|---|---|
| `X-Request-ID` | UUID assigned to the request — use for tracing/debugging |
| `X-Process-Time-Ms` | Time the server spent processing the request (ms) |

---

## Endpoints

### `GET /health`

**Health probe.** Returns `200 OK` when the server is alive. Use for Kubernetes liveness checks.

**Response:**
```json
{
  "status": "ok",
  "version": "2.0.0",
  "providers_available": ["openai", "anthropic"]
}
```

---

### `GET /models`

**List all supported LLM models** with pricing, context window, and recommended use case.

**Response:**
```json
[
  {
    "id": "gpt-4-turbo",
    "provider": "openai",
    "context_window_tokens": 128000,
    "input_cost_per_1k": 0.01,
    "output_cost_per_1k": 0.03,
    "recommended_for": "Complex, multi-file project generation",
    "available": true
  }
]
```

### `GET /models/{model_id}`

Get details for a single model. Returns `404` if not found.

---

### `POST /generate`

**Queue a new code-generation job.** Returns `202 Accepted` immediately with a `session_id`.

**Request body:**

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `prompt` | `string` | ✅ | — | Plain-English description (min 10 chars) |
| `model` | `string` | | `gpt-4-turbo` | LLM model ID |
| `temperature` | `float` | | `0.1` | Sampling temperature (0.0–2.0) |
| `step_mode` | `string` | | `default` | `default` \| `lite` \| `clarify` \| `self_heal` |
| `provider` | `string` | | `openai` | `openai` \| `anthropic` \| `azure` \| `local` |
| `context_files` | `object` | | `null` | Seed files as `{filename: content}` |

**Response (202):**
```json
{
  "session_id": "a1b2c3d4-e5f6-...",
  "status": "pending",
  "message": "Generation queued. Poll /sessions/a1b2c3d4-... for results."
}
```

---

### `POST /improve`

**Improve an existing session's files.** The session must have `status: done`.

**Request body:**

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `session_id` | `string` | ✅ | — | ID of an existing `done` session |
| `instruction` | `string` | ✅ | — | What to change (min 5 chars) |
| `model` | `string` | | `gpt-4-turbo` | LLM model to use |
| `temperature` | `float` | | `0.1` | Sampling temperature |
| `diff_timeout` | `int` | | `3` | Diff merge timeout in seconds (1–30) |

**Response (202):**
```json
{
  "session_id": "a1b2c3d4-...",
  "status": "running",
  "changed_files": [],
  "files": [],
  "token_stats": null
}
```

**Error responses:**
- `404` — session not found
- `409` — session is not `done` yet

---

### `GET /sessions`

**List all sessions.** Returns an array of `SessionResponse` objects.

---

### `GET /sessions/{session_id}`

**Get a specific session** by ID.

**Response (200):**
```json
{
  "session_id": "a1b2c3d4-...",
  "status": "done",
  "created_at": "2026-03-31T10:00:00.000Z",
  "updated_at": "2026-03-31T10:00:45.000Z",
  "prompt": "Build a FastAPI REST API with SQLite and JWT authentication.",
  "model": "gpt-4-turbo",
  "step_mode": "default",
  "files": [
    { "filename": "main.py",    "language": "python", "line_count": 84, "content": "..." },
    { "filename": "models.py",  "language": "python", "line_count": 31, "content": "..." },
    { "filename": "run.sh",     "language": "bash",   "line_count": 5,  "content": "..." }
  ],
  "token_stats": {
    "prompt_tokens": 418,
    "completion_tokens": 2000,
    "total_tokens": 2418,
    "estimated_cost_usd": 0.07254
  },
  "error": null
}
```

**Error:** `404` if not found.

---

### `DELETE /sessions/{session_id}`

**Delete a session.** Returns `200` on success, `404` if not found.

---

## Session Lifecycle

```
POST /generate
      │
      ▼
  PENDING  ──► job queued in background
      │
      ▼
  RUNNING  ──► LLM is generating code
      │
      ├──► DONE    (files[] populated, token_stats available)
      └──► FAILED  (error field contains the reason)
```

---

## Error Responses

All errors follow this structure:

```json
{
  "detail": "Human-readable error message.",
  "type": "ExceptionClassName"
}
```

| Status | Meaning |
|---|---|
| `422` | Validation error — check `detail` for field-level errors |
| `404` | Resource not found |
| `409` | Conflict — session not in the expected state |
| `500` | Internal server error |
