# ForgeAI — Architecture Overview

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## System Layers

```
┌─────────────────────────────────────────────────────────────┐
│                        Clients                              │
│   CLI (fai)  │  REST API consumers  │  CI/CD pipelines      │
└──────────────┬──────────────────────┬───────────────────────┘
               │                      │
               ▼                      ▼
┌──────────────────────────────────────────────────────────────┐
│                    Interface Layer                           │
│  cli.py (Typer + Rich)    │    api/ (FastAPI + Uvicorn)     │
│                           │    app.py  middleware  routers   │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    Service Layer                             │
│  services/code_generator.py   (CodeGeneratorService)        │
│  services/session_store.py    (SessionStore / Redis)         │
│  services/rate_limiter.py     (RateLimiter)                  │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    Utility Layer                             │
│  utils/prompt_enhancer.py    utils/cost_estimator.py        │
│  utils/validators.py         utils/logger.py                 │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    AI Pipeline Layer                         │
│  code_forge/core/ai.py         (LangChain AI wrapper)        │
│  code_forge/core/default/steps (gen_code, improve_fn)        │
│  code_forge/preprompts/        (system prompt templates)     │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    LLM Providers                             │
│  OpenAI  │  Anthropic Claude  │  Azure OpenAI  │  Local      │
└──────────────────────────────────────────────────────────────┘
```

---

## Key Design Decisions

### 1. Service layer extraction
The original `code_forge` pipeline was CLI-only — it called `sys.exit()` on failure and wrote directly to disk. `CodeGeneratorService` wraps it into a stateless, testable class callable from anywhere: the API, the CLI, tests, webhooks.

### 2. Async job lifecycle
Code generation can take 30–120 seconds. Rather than blocking the HTTP connection, `POST /generate` queues a FastAPI `BackgroundTask` and returns `202 Accepted` with a `session_id` immediately. Clients poll `GET /sessions/{id}`.

### 3. Swappable session store
`SessionStore` (in-memory) and `RedisSessionStore` (production) share an identical public interface:
```
create() → get() → mark_running() → mark_done() / mark_failed() → delete()
```
Swapping from in-memory to Redis requires changing one line in `api/app.py`.

### 4. Prompt enhancement before the LLM call
`PromptEnhancer` runs in <1ms, makes zero LLM calls, and injects framework-specific hints automatically. This measurably improves output quality for short prompts — without increasing cost.

### 5. Cost estimation before every job
`CostEstimator` gives a pre-flight USD estimate before any API call. The CLI shows this automatically; in `--dry-run` mode it stops there. If the estimate exceeds $0.10 the CLI asks for confirmation.

### 6. Structured error surface
All failure modes raise `ForgeAIError` instead of calling `sys.exit()` or returning raw exceptions. Routers catch this and translate it into proper HTTP error responses with a consistent `{"detail": "..."}` shape.

---

## Data Flow — Generation Job

```
Client
  │
  │  POST /generate  {"prompt": "Build a payments API"}
  │
  ▼
generate.py router
  ├── session_store.create()          → session_id, status=PENDING
  ├── background_tasks.add_task(...)  → returns 202 immediately
  │
  └── (background) _run_generation()
        ├── session_store.mark_running()
        ├── prompt_enhancer.enhance(prompt)
        ├── CodeGeneratorService.generate(enhanced_prompt)
        │     ├── AI._build_ai()              → LangChain AI object
        │     ├── gen_code(ai, prompt, ...)   → {filename: content}
        │     └── _to_generated_files(...)    → List[GeneratedFile]
        └── session_store.mark_done(files, token_stats)

Client polls:
  GET /sessions/{session_id}  →  status=done, files=[...]
```

---

## Adding a New Router

1. Create `api/routers/your_feature.py` with a `router = APIRouter()`
2. Add your route handlers
3. Import and register in `api/app.py`:
   ```python
   from api.routers import your_feature
   app.include_router(your_feature.router, prefix="/your-feature", tags=["YourFeature"])
   ```
4. Add Pydantic schemas in `models/schemas.py`
5. Add tests in `tests/test_your_feature.py`

---

## Adding a New LLM Provider

1. Add the model IDs to `utils/cost_estimator.py` (`_PRICING` dict)
2. Add them to `utils/validators.py` (`_KNOWN_MODELS` set)
3. Add them to `api/routers/models.py` (`_MODELS` list)
4. Wire the provider in `services/code_generator.py` (`_build_ai`)
5. Update `.env.template` with the new `*_API_KEY` variable
