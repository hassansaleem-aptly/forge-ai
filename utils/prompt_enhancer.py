"""
utils/prompt_enhancer.py  –  ForgeAI prompt quality booster

Before sending a raw user prompt to the LLM, this module enriches it with:
  1. Detected tech-stack keywords → framework-specific hints injected
  2. Ambiguous language cleanup   → vague words replaced with precise ones
  3. Punctuation normalisation    → ensures clean sentence termination

This is a pure text transform — no LLM call, no I/O, runs in <1ms.
Measurably improves output quality, especially for short or vague prompts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List


# ── Framework hint table ──────────────────────────────────────────────────────
# key: substring to detect in the prompt (lowercase)
# value: precise instruction injected into the enhanced prompt

_FRAMEWORK_HINTS: dict[str, str] = {
    "fastapi":    "Use FastAPI with Pydantic models and async route handlers.",
    "django":     "Use Django with models.py, views.py, and urls.py structure.",
    "flask":      "Use Flask with blueprints and an application factory pattern.",
    "react":      "Use functional React components with hooks (no class components).",
    "vue":        "Use Vue 3 Composition API with <script setup> syntax.",
    "express":    "Use Express.js with async/await and centralised error middleware.",
    "nextjs":     "Use Next.js 14+ App Router with server components where appropriate.",
    "next.js":    "Use Next.js 14+ App Router with server components where appropriate.",
    "sqlalchemy": "Use SQLAlchemy 2.0+ with declarative models and async sessions.",
    "postgres":   "Include a PostgreSQL schema with CREATE TABLE statements.",
    "postgresql": "Include a PostgreSQL schema with CREATE TABLE statements.",
    "redis":      "Include Redis client setup with connection pooling.",
    "docker":     "Include a production-ready multi-stage Dockerfile.",
    "graphql":    "Expose a GraphQL schema with queries, mutations, and types.",
    "celery":     "Use Celery with a Redis broker for background task processing.",
    "pytest":     "Include a pytest test suite with at least one test per function.",
}

# ── Ambiguous phrase cleanup ──────────────────────────────────────────────────
# Patterns that confuse LLMs replaced with clearer language

_AMBIGUOUS_PHRASES: list[tuple[str, str]] = [
    (r"\bsomething\b", "the described functionality"),
    (r"\bstuff\b",     "the required components"),
    (r"\bthings\b",    "the necessary elements"),
    (r"\betc\.?\b",    ""),
    (r"\bbasically\b", ""),
    (r"\bkinda\b",     ""),
    (r"\bsomehow\b",   ""),
]


# ── Result dataclass ──────────────────────────────────────────────────────────

@dataclass
class EnhancedPrompt:
    original:       str
    enhanced:       str
    detected_stack: List[str] = field(default_factory=list)
    hints_added:    List[str] = field(default_factory=list)
    was_modified:   bool = False


# ── Public API ────────────────────────────────────────────────────────────────

def enhance(prompt: str) -> EnhancedPrompt:
    """
    Return an EnhancedPrompt containing the original and the enriched version.

    The original string is never mutated.

    Parameters
    ----------
    prompt : str
        Raw user prompt, as typed.

    Returns
    -------
    EnhancedPrompt
        .enhanced      — enriched prompt ready to send to the LLM
        .detected_stack — list of recognised framework keywords
        .hints_added   — list of hint strings injected
        .was_modified  — True if the enhanced prompt differs from the original
    """
    lower = prompt.lower()
    text = prompt

    # 1. Detect tech stack and collect hints (deduplicate)
    detected_stack: List[str] = []
    hints: List[str] = []
    seen_hints: set[str] = set()

    for keyword, hint in _FRAMEWORK_HINTS.items():
        if keyword in lower and hint not in seen_hints:
            detected_stack.append(keyword)
            hints.append(hint)
            seen_hints.add(hint)

    # 2. Clean up ambiguous language
    for pattern, replacement in _AMBIGUOUS_PHRASES:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    # 3. Normalise trailing punctuation
    text = text.strip()
    if text and text[-1] not in ".!?":
        text += "."

    # 4. Collapse multiple spaces left by removals
    text = re.sub(r"  +", " ", text)

    # 5. Append framework hints as a structured block
    if hints:
        hint_block = "\n\nAdditional technical requirements:\n" + "\n".join(
            f"- {h}" for h in hints
        )
        text += hint_block

    was_modified = text != prompt
    return EnhancedPrompt(
        original=prompt,
        enhanced=text,
        detected_stack=detected_stack,
        hints_added=hints,
        was_modified=was_modified,
    )


def summarize_stack(detected: List[str]) -> str:
    """Human-readable stack summary for CLI display and logging."""
    return " + ".join(detected) if detected else "unspecified"
