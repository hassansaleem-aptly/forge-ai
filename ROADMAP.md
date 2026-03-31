# ForgeAI — Roadmap

> This document reflects the intended direction of ForgeAI. Priorities may shift based on community feedback.
> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## ✅ v2.0 — Current Release

- FastAPI REST API with async job lifecycle
- Session tracking (pending → running → done / failed)
- Prompt Enhancer — auto-injects framework-specific hints
- Cost Estimator — pre-flight token & USD cost display
- Language detection on every generated file
- Multi-model support (OpenAI, Anthropic, Azure, Local)
- Step modes: `default`, `lite`, `clarify`, `self_heal`
- Rich CLI (`fai generate`, `fai cost`, `fai serve`)
- 34-assertion unit test suite — zero LLM calls
- Docker + docker-compose setup

---

## 🔜 v2.1 — Streaming & Real-Time Output

- [ ] WebSocket endpoint (`/ws/sessions/{id}`) for real-time token streaming
- [ ] Server-Sent Events (SSE) fallback for clients that don't support WebSockets
- [ ] Live progress updates in CLI (`fai generate --stream`)
- [ ] Streaming support for the improve pipeline

---

## 🔜 v2.2 — Persistence & Scale

- [ ] Redis-backed `SessionStore` (drop-in replacement, zero router changes)
- [ ] PostgreSQL session history (searchable, paginated)
- [ ] Per-user API key authentication middleware
- [ ] Rate limiting (`slowapi` integration)
- [ ] Celery task queue for multi-worker generation jobs

---

## 🔜 v2.3 — Integrations

- [ ] **GitHub Action**: `forge-ai-generate` — scaffold a service directly in CI
- [ ] **VS Code Extension**: calls `/generate` and `/improve` from the editor
- [ ] **Slack Bot**: trigger generation from a Slack slash command
- [ ] **OpenAPI SDK**: auto-generated Python + TypeScript clients from the FastAPI schema
- [ ] **Webhook callbacks**: notify a URL when a session reaches `done` or `failed`

---

## 🔜 v3.0 — Intelligence Upgrades

- [ ] Multi-turn conversation mode — refine generated code through dialogue
- [ ] Automatic test generation for every produced file
- [ ] Dependency vulnerability scanning on generated `requirements.txt` / `package.json`
- [ ] Architecture diagram generation from prompt (Mermaid / PlantUML)
- [ ] Auto-deploy to Vercel / Railway / Render from CLI

---

## 💬 Have an idea?

Open a [Feature Request](https://github.com/hassansaleem-aptly/forge-ai/issues/new?template=feature_request.md) — all suggestions are read and considered.
