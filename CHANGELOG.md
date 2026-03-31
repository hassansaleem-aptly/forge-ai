# Changelog

All notable changes to **ForgeAI** are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
ForgeAI uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] — 2025-04-01

### Added
- **REST API** — FastAPI server with full async job lifecycle (`/generate`, `/improve`, `/sessions`, `/health`)
- **Session tracking** — every job gets a UUID; poll status from `pending → running → done / failed`
- **Prompt Enhancer** — detects tech-stack keywords (`fastapi`, `react`, `postgres`, `docker`, …) and auto-injects framework-specific hints before the LLM call
- **Cost Estimator** — pre-flight token and USD cost estimate shown in CLI and available via API, covering all major OpenAI and Anthropic models
- **Language detection** — every generated file is tagged with its language (`python`, `typescript`, `bash`, etc.)
- **`fai` CLI** — upgraded entry point with `generate`, `cost`, and `serve` sub-commands; Rich-formatted output
- **Request middleware** — `X-Request-ID` and `X-Process-Time-Ms` headers on every API response
- **34-assertion unit test suite** — covers Prompt Enhancer, Cost Estimator, and Session Store; zero LLM calls, completes in under 2 seconds
- **`pyproject.toml`** — consolidated dependency manifest with dev and docs groups

### Changed
- Renamed project from `code-forge` → **`forge-ai`** (CLI: `cforge` → `fai`)
- Extracted AI pipeline into `services/code_generator.py` (`CodeGeneratorService`) — callable from API, CLI, or tests without modification
- Extracted all Pydantic schemas into `models/schemas.py` — single source of truth for every API contract
- Replaced `sys.exit()` error handling with `ForgeAIError` exception — clean error surface for programmatic callers
- Session store uses a minimal, Redis-swappable interface (`create / get / mark_* / delete`)

### Fixed
- Ambiguous phrases (`stuff`, `things`, `etc.`) in prompts no longer reach the LLM raw
- Missing trailing punctuation in prompts is normalised before enhancement

---

## [1.0.0] — 2025-03-29

### Added
- Initial release as `code-forge`
- CLI-based AI code generation from plain-English prompts (`cforge`)
- Improve mode (`--improve`) for iterating on existing codebases
- Multi-model support: OpenAI, Anthropic Claude, Azure OpenAI, local models
- Vision input support for architecture diagrams and UI mockups
- Step modes: `default`, `lite`, `clarify`, `self_heal`
- Custom preprompts via `--use-custom-preprompts`
- Benchmark runners for APPS and MBPP datasets
- Token usage logging and cost reporting
- Git staging of generated files
- LangChain SQLite response cache

---

## [Unreleased]

### Planned
- Redis-backed session store for multi-instance deployments
- WebSocket endpoint for real-time streaming generation output
- GitHub Action: `forge-ai-generate` for CI/CD scaffolding
- VS Code extension using the `/generate` and `/improve` endpoints
- Per-project session history and file diffing in the API
- OpenAPI client SDK auto-generated from the FastAPI schema
