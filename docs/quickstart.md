# ForgeAI — Quickstart Guide

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

Get from zero to a running ForgeAI generation in under 5 minutes.

---

## 1. Clone and Install

```bash
git clone https://github.com/hassansaleem-aptly/forge-ai.git
cd forge-ai
poetry install
```

---

## 2. Configure Your API Key

```bash
cp .env.template .env
```

Open `.env` and set at least one provider key:

```bash
OPENAI_API_KEY=sk-...          # OpenAI (recommended to start)
# ANTHROPIC_API_KEY=sk-ant-... # Anthropic Claude (optional)
```

---

## 3. Generate Your First Project

```bash
# Create a project folder with a prompt
mkdir -p projects/my-api
echo "Build a FastAPI REST API with SQLite and JWT authentication. Include a /users endpoint." \
  > projects/my-api/prompt

# Run ForgeAI
fai generate projects/my-api
```

ForgeAI will:
1. Enhance your prompt with FastAPI-specific hints
2. Show you a cost estimate
3. Call the LLM and generate all files into `projects/my-api/`

---

## 4. Preview Cost First (No LLM Call)

```bash
fai cost projects/my-api --model gpt-4-turbo
```

Output:
```
┌─────────────────────────────────────────┐
│         💰 Pre-flight Estimate           │
├──────────────────────────┬──────────────┤
│ Model                    │ gpt-4-turbo  │
│ Est. prompt tokens       │          312 │
│ Est. completion tokens   │        2,000 │
│ Est. total tokens        │        2,312 │
│ Est. cost (USD)          │    $0.06936  │
└──────────────────────────┴──────────────┘
```

---

## 5. Improve Generated Code

```bash
echo "Add rate limiting (100 req/min) and request logging to all endpoints." \
  > projects/my-api/prompt

fai generate projects/my-api --improve
```

---

## 6. Use the REST API

Start the server:

```bash
fai serve
# Or in dev mode with hot reload:
fai serve --reload
```

Generate via HTTP:

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Build a FastAPI REST API with SQLite and JWT authentication."}'
```

Response:
```json
{
  "session_id": "a1b2c3d4-...",
  "status": "pending",
  "message": "Generation queued. Poll /sessions/a1b2c3d4-... for results."
}
```

Poll for results:

```bash
curl http://localhost:8000/sessions/a1b2c3d4-...
```

---

## 7. Run with Docker

```bash
cp .env.template .env   # fill in your API key
docker compose up api
```

The API is available at `http://localhost:8000`.

---

## 8. Run Tests

```bash
# All unit tests — no LLM calls, completes in <3s
make test

# With coverage
make test-cov
```

---

## Next Steps

- Read the [API Reference](api_reference.md) for all endpoints
- Read [Architecture](architecture.md) to understand how the layers fit together
- See [CONTRIBUTING.md](../CONTRIBUTING.md) to add a feature or fix a bug
- See [ROADMAP.md](../ROADMAP.md) for what's coming next
