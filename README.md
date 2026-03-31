# ⚡ ForgeAI

[![Python](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000)](https://github.com/psf/black)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)](#running-tests)
[![GitHub Repo stars](https://img.shields.io/github/stars/hassansaleem-aptly/forge-ai?style=social)](https://github.com/hassansaleem-aptly/forge-ai)

> **AI-powered code generation & improvement engine — for developers and teams.**
>
> Describe what you want to build in plain English.
> ForgeAI generates a complete, runnable project, then iterates on it on command.

---

## Why ForgeAI

Most AI code tools are one-shot chat interfaces.
**ForgeAI is an engine** — a service layer any tool can call:

```
CLI             →  fai generate projects/my-api
CI/CD pipeline  →  POST /generate  {"prompt": "scaffold a payments service"}
VS Code ext.    →  POST /improve   {"session_id": "...", "instruction": "add tests"}
Web dashboard   →  GET  /sessions/{id}  → poll until done, download files
```

The same AI pipeline — now accessible from everywhere.

---

## Features

| | Feature | Description |
|---|---|---|
| 🔨 | **Generate** | Full projects from a single plain-English prompt |
| 🔁 | **Improve** | Existing code with natural-language instructions |
| 🌐 | **REST API** | FastAPI server with interactive docs at `/docs` |
| 🔄 | **Session tracking** | Async jobs — submit, poll, retrieve, delete |
| 💡 | **Prompt Enhancer** | Detects your stack, injects framework-specific hints automatically |
| 💰 | **Cost Estimator** | Pre-flight token & cost estimate before any LLM call |
| 🏷️ | **Language Detection** | Every generated file tagged with its language |
| 🤖 | **Multi-model** | OpenAI, Anthropic Claude, Azure OpenAI, local models |
| 🧪 | **Self-heal mode** | Agent re-runs and auto-patches code on execution failure |
| 📊 | **Token logging** | Per-session usage stats and cost tracking |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| API framework | FastAPI + Pydantic v2 |
| LLM abstraction | LangChain (OpenAI, Anthropic, Azure) |
| CLI | Typer + Rich |
| Dependency management | Poetry |
| Testing | Pytest (30+ assertions, zero LLM calls in unit tests) |
| Code quality | Ruff, Black, pre-commit |

---

## Project Structure

```
forge-ai/
├── api/
│   ├── app.py                   # FastAPI app — CORS, middleware, router registration
│   ├── middleware.py             # X-Request-ID + X-Process-Time-Ms headers
│   └── routers/
│       ├── generate.py           # POST /generate   — queue a generation job
│       ├── improve.py            # POST /improve    — improve an existing session
│       ├── sessions.py           # GET/DELETE /sessions/{id}
│       └── health.py             # GET /health
│
├── models/
│   └── schemas.py                # All Pydantic v2 request/response contracts
│
├── services/
│   ├── code_generator.py         # Core generation + improve service
│   └── session_store.py          # In-memory session state (Redis-swappable)
│
├── utils/
│   ├── prompt_enhancer.py        # Auto-enrich prompts with stack-specific hints
│   └── cost_estimator.py         # Pre-flight token & cost estimate
│
├── cli.py                        # ForgeAI CLI  (fai generate / cost / serve)
├── pyproject.toml                # Dependencies + entry points
│
├── tests/
│   ├── conftest.py
│   ├── test_prompt_enhancer.py   # 13 assertions
│   ├── test_cost_estimator.py    #  8 assertions
│   └── test_session_store.py    # 13 assertions
│
└── code_forge/                   # Original core pipeline (preserved, not rewritten)
    ├── applications/cli/         # Original CLI entry point
    ├── core/                     # AI, diff, memory, steps
    ├── benchmark/                # APPS + MBPP benchmark runners
    ├── preprompts/               # System prompt templates
    └── tools/                    # Custom step implementations
```

---

## Quickstart

### 1. Clone and install

```bash
git clone https://github.com/hassansaleem-aptly/forge-ai.git
cd forge-ai
poetry install
```

### 2. Configure your API key

```bash
cp .env.template .env
# Open .env and add your key:
# OPENAI_API_KEY=sk-...
```

Supported providers:

```bash
OPENAI_API_KEY=sk-...              # OpenAI (default)
ANTHROPIC_API_KEY=sk-ant-...       # Anthropic Claude
AZURE_OPENAI_API_KEY=...           # Azure OpenAI
LOCAL_MODEL=1                      # Local models (WizardCoder, Code Llama)
```

---

## CLI Usage

### Generate a new project

```bash
# Create a project folder with a prompt file
mkdir -p projects/my-api
echo "Build a FastAPI REST API with SQLite and JWT authentication." \
  > projects/my-api/prompt

# Run ForgeAI
fai generate projects/my-api
```

### Preview cost before running

```bash
fai cost projects/my-api --model gpt-4-turbo

# Output:
# ┌─────────────────────────────────────────┐
# │         💰 Pre-flight Estimate           │
# ├──────────────────────────┬──────────────┤
# │ Model                    │ gpt-4-turbo  │
# │ Est. prompt tokens       │          312 │
# │ Est. completion tokens   │        2,000 │
# │ Est. total tokens        │        2,312 │
# │ Est. cost (USD)          │    $0.06936  │
# └──────────────────────────┴──────────────┘
```

### Improve existing code

```bash
echo "Add rate limiting and request validation to all endpoints." \
  > projects/my-api/prompt

fai generate projects/my-api --improve
```

### Choose a step mode

```bash
fai generate projects/my-api --steps lite       # generate only, skip execution
fai generate projects/my-api --steps clarify    # ask questions first
fai generate projects/my-api --steps self_heal  # auto-patch on failure
```

### Use a different model

```bash
fai generate projects/my-api --model claude-3-sonnet
fai generate projects/my-api --model gpt-4o
```

### Launch the REST API server

```bash
fai serve                          # default: 0.0.0.0:8000
fai serve --port 9000 --reload     # dev mode with hot reload
fai serve --workers 4              # production multi-worker
```

---

## REST API

Interactive docs: **`http://localhost:8000/docs`**

### Generate

```http
POST /generate
Content-Type: application/json

{
  "prompt": "Build a FastAPI REST API with SQLite and JWT authentication.",
  "model": "gpt-4-turbo",
  "step_mode": "default"
}
```

Response (HTTP 202 — returned immediately):

```json
{
  "session_id": "a1b2c3d4-...",
  "status": "pending",
  "message": "Generation queued. Poll /sessions/a1b2c3d4-... for results."
}
```

### Poll for results

```http
GET /sessions/a1b2c3d4-...
```

```json
{
  "session_id": "a1b2c3d4-...",
  "status": "done",
  "files": [
    { "filename": "main.py",       "language": "python",   "line_count": 84  },
    { "filename": "models.py",     "language": "python",   "line_count": 31  },
    { "filename": "requirements.txt", "language": "text",  "line_count": 6   },
    { "filename": "run.sh",        "language": "bash",     "line_count": 5   }
  ],
  "token_stats": {
    "total_tokens": 2418,
    "estimated_cost_usd": 0.07254
  }
}
```

### Improve

```http
POST /improve
Content-Type: application/json

{
  "session_id": "a1b2c3d4-...",
  "instruction": "Add rate limiting and request validation to all endpoints."
}
```

### Full API reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/generate` | Queue a new generation job |
| `POST` | `/improve` | Improve an existing session |
| `GET`  | `/sessions` | List all sessions |
| `GET`  | `/sessions/{id}` | Get session status and files |
| `DELETE` | `/sessions/{id}` | Remove a session |
| `GET`  | `/health` | Service health and configured providers |

---

## Prompt Enhancer

Before sending your prompt to the LLM, ForgeAI scans it for known
framework keywords and injects precise, model-friendly instructions:

```
Input:
  "Build a REST API using FastAPI backed by Postgres."

Enhanced:
  "Build a REST API using FastAPI backed by Postgres.

   Additional technical requirements:
   - Use FastAPI with Pydantic models and async route handlers.
   - Include a PostgreSQL schema with CREATE TABLE statements."
```

This runs in <1ms, makes zero LLM calls, and measurably improves output
quality — especially for short or ambiguous prompts.

Detected frameworks: `fastapi` `django` `flask` `react` `vue` `nextjs`
`express` `sqlalchemy` `postgres` `redis` `docker` `graphql` `celery` `pytest`

---

## Session Lifecycle

```
POST /generate
      │
      ▼
  PENDING  ──► job is queued in background
      │
      ▼
  RUNNING  ──► LLM is generating code
      │
      ├──► DONE    (files[] is populated, token_stats available)
      │
      └──► FAILED  (error field contains the reason)
```

---

## Step Modes

| Mode | What it does |
|---|---|
| `default` | Full pipeline: generate → entrypoint → execute |
| `lite` | Generate only — skip entrypoint and execution |
| `clarify` | Agent asks clarifying questions before writing code |
| `self_heal` | Run code; if it fails, auto-patch and retry |

---

## Supported Models

| Provider | Models |
|---|---|
| OpenAI | `gpt-4-turbo`, `gpt-4o`, `gpt-4o-mini`, `gpt-3.5-turbo` |
| Anthropic | `claude-3-opus`, `claude-3-sonnet`, `claude-3-haiku` |
| Azure OpenAI | Any model, via `AZURE_OPENAI_API_KEY` + `--azure_endpoint` |
| Local | WizardCoder, Code Llama — set `LOCAL_MODEL=1` |

---

## Running Tests

```bash
# Unit tests — no LLM calls, no network, completes in <2 seconds
pytest tests/ -v

# With coverage
pytest tests/ --cov=. --cov-report=term-missing

# Original test suite
pytest tests/ -m "not requires_key"
```

---

## Architecture Decisions

**Why a service layer?**
The original pipeline was only callable from the CLI. Extracting it into
`services/code_generator.py` means the same logic runs from the API,
the CLI, tests, and future integrations — with no code duplication.

**Why in-memory session store?**
Simplicity and testability. `SessionStore` has a minimal interface
(`create` / `get` / `mark_*` / `delete`) — swap the implementation for
Redis or PostgreSQL without touching a single router.

**Why preserve `code_forge/`?**
The original core pipeline is battle-tested. ForgeAI adds structured
layers around it — it doesn't rewrite what already works.

**Why async background tasks instead of a task queue?**
FastAPI's `BackgroundTasks` is sufficient for single-instance deployments
and keeps the setup dependency-free. For multi-instance production, drop
in Celery or ARQ by replacing the background task call in the routers.

---

## Production Checklist

- [ ] Replace `session_store` singleton with a Redis-backed implementation
- [ ] Set `allow_origins` in `api/app.py` to your frontend domain
- [ ] Add API key authentication middleware
- [ ] Run behind a reverse proxy (nginx / Caddy)
- [ ] Set `workers` > 1 in `fai serve --workers N`
- [ ] Configure structured logging (JSON format for log aggregation)

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).
Run `pre-commit install` after cloning to enable automatic linting.
Run `pre-commit install` after cloning to enable automatic linting.

---

## License

MIT — see [LICENSE](LICENSE).

---

## Author

**Hassan Saleem** · [@hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## Security

Found a vulnerability? Please **do not** open a public issue.
Read [SECURITY.md](SECURITY.md) for responsible disclosure instructions.

---

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a full history of releases and changes.

---

## Community

| | |
|---|---|
| 🐛 Bug reports | [Open an issue](.github/ISSUE_TEMPLATE/bug_report.md) |
| 💡 Feature requests | [Open an issue](.github/ISSUE_TEMPLATE/feature_request.md) |
| 💬 Questions & ideas | [GitHub Discussions](https://github.com/hassansaleem-aptly/forge-ai/discussions) |
| 🤝 Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) |
| 📜 Code of Conduct | [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) |
