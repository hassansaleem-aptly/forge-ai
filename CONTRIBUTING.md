# Contributing to ForgeAI

Thank you for taking the time to contribute. Every bug report, feature suggestion,
and pull request makes ForgeAI better.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How to Report a Bug](#how-to-report-a-bug)
- [How to Request a Feature](#how-to-request-a-feature)
- [Development Setup](#development-setup)
- [Making a Pull Request](#making-a-pull-request)
- [Commit Message Style](#commit-message-style)
- [Code Style](#code-style)
- [Running Tests](#running-tests)

---

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md).
By participating you agree to abide by its terms.

---

## How to Report a Bug

1. Search [existing issues](https://github.com/hassansaleem-aptly/forge-ai/issues) first —
   your bug may already be tracked.
2. Open a **Bug Report** using the issue template.
3. Include:
   - ForgeAI version (`fai --version`)
   - Python version (`python --version`)
   - Operating system
   - Exact command you ran
   - Full error output (copy from terminal, not a screenshot)
   - Minimal prompt that reproduces the issue

---

## How to Request a Feature

1. Check the [Changelog](CHANGELOG.md) and open issues — it may already be planned.
2. Open a **Feature Request** using the issue template.
3. Describe the use case, not just the implementation. A clear "I want to be able to X
   so that Y" helps prioritise effectively.

---

## Development Setup

```bash
# 1. Fork the repo, then clone your fork
git clone https://github.com/<your-username>/forge-ai.git
cd forge-ai

# 2. Install dependencies (requires Python 3.10–3.12 and Poetry)
poetry install

# 3. Install pre-commit hooks
pre-commit install

# 4. Copy the environment template
cp .env.template .env
# Add your OPENAI_API_KEY (or ANTHROPIC_API_KEY) to .env

# 5. Verify the setup
pytest tests/ -v
```

---

## Making a Pull Request

1. **Create a branch** from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   # or
   git checkout -b fix/short-description
   ```

2. **Make your changes.** Keep commits small and focused.

3. **Add or update tests.** Every new utility function, service method, or API
   endpoint should have at least one test. Unit tests in `tests/` must run without
   an API key.

4. **Run the full check suite locally:**
   ```bash
   pytest tests/ -v
   ruff check .
   black --check .
   ```

5. **Push and open a PR** against the `main` branch.

6. Fill in the PR template — description, linked issue, and testing notes.

### PR Rules

| Rule | Detail |
|---|---|
| Target branch | `main` only |
| CI must pass | All checks in `.github/workflows/ci.yml` must be green |
| One concern per PR | Split unrelated changes into separate PRs |
| Breaking changes | Discuss in an issue before implementing |
| `code_forge/` core | Changes to the original core package require extra review |

---

## Commit Message Style

ForgeAI uses [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short summary>

[optional body]

[optional footer]
```

**Types:** `feat` · `fix` · `docs` · `refactor` · `test` · `chore` · `ci`

**Examples:**
```
feat(api): add streaming endpoint for real-time generation output
fix(enhancer): deduplicate hints when multiple postgres keywords detected
docs(readme): add production deployment checklist
test(session_store): cover mark_failed with error propagation
chore(deps): bump fastapi to 0.111.0
```

---

## Commit Message Style

Keep changes inside the scope of your branch. Avoid committing:
- `.env` files or any file containing secrets
- Generated project output (`projects/*/workspace/`)
- LangChain cache (`.langchain.db`)

---

## Code Style

ForgeAI uses **Black** for formatting and **Ruff** for linting.
Both run automatically via pre-commit on every commit.

To run manually:
```bash
black .
ruff check . --fix
```

Type hints are required on all public functions and class methods.
Docstrings follow the NumPy style already used throughout the codebase.

---

## Running Tests

```bash
# Fast unit tests — no API key needed, completes in <2 seconds
pytest tests/ -v

# Skip tests that require a real API key
pytest tests/ -m "not requires_key" -v

# With coverage report
pytest tests/ --cov=. --cov-report=term-missing
```

Tests that make real LLM calls must be decorated:
```python
import pytest

@pytest.mark.requires_key
def test_real_generation():
    ...
```

---

## Questions?

Open a [Discussion](https://github.com/hassansaleem-aptly/forge-ai/discussions)
or reach out via the issue tracker. We're happy to help.
