"""
utils/validators.py  –  ForgeAI reusable input validators

Pure functions — no I/O, no side-effects.
Used by Pydantic field validators in models/schemas.py and by the CLI
before making any LLM call.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional


# ── Result type ───────────────────────────────────────────────────────────────

@dataclass
class ValidationResult:
    valid:    bool
    errors:   List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def add_error(self, msg: str) -> None:
        self.errors.append(msg)
        self.valid = False

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg)


# ── Prompt validation ─────────────────────────────────────────────────────────

# Minimum meaningful prompt length
_MIN_PROMPT_CHARS = 10

# If a prompt looks like it's asking for something dangerous, warn the caller
_SENSITIVE_PATTERNS = [
    r"\b(hack|exploit|bypass|malware|ransomware|keylogger)\b",
]


def validate_prompt(prompt: str) -> ValidationResult:
    """
    Validate a raw user prompt before it reaches the LLM.

    Checks:
    - Not empty / whitespace-only
    - Meets minimum length
    - Not suspiciously short (1–2 words)
    - Warns on potentially sensitive keywords

    Returns
    -------
    ValidationResult
        .valid   — False if any hard error is found
        .errors  — List of blocking error messages
        .warnings — List of non-blocking advisory messages
    """
    result = ValidationResult(valid=True)
    text   = prompt.strip()

    if not text:
        result.add_error("Prompt must not be empty.")
        return result

    if len(text) < _MIN_PROMPT_CHARS:
        result.add_error(
            f"Prompt is too short ({len(text)} chars). "
            f"Please provide at least {_MIN_PROMPT_CHARS} characters."
        )

    word_count = len(text.split())
    if word_count < 3:
        result.add_warning(
            "Prompt is very short. More detail leads to better generated code."
        )

    for pattern in _SENSITIVE_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            result.add_warning(
                "Prompt contains potentially sensitive keywords. "
                "ForgeAI will decline requests that violate our usage policy."
            )
            break

    return result


# ── Model name validation ─────────────────────────────────────────────────────

_KNOWN_MODELS = {
    # OpenAI
    "gpt-4-turbo", "gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo",
    # Anthropic
    "claude-3-opus", "claude-3-sonnet", "claude-3-haiku",
    "claude-3-5-sonnet", "claude-3-5-haiku",
}


def validate_model_name(model: str) -> ValidationResult:
    """
    Validate an LLM model identifier.

    Does not block unknown model names (users may be on Azure or running
    local models) but warns when the model isn't in the known set.
    """
    result = ValidationResult(valid=True)

    if not model or not model.strip():
        result.add_error("Model name must not be empty.")
        return result

    if model.lower() not in _KNOWN_MODELS:
        result.add_warning(
            f"Model '{model}' is not in the known model list. "
            "If this is a custom or local model, ensure it's configured correctly."
        )

    return result


# ── Temperature validation ────────────────────────────────────────────────────

def validate_temperature(temperature: float) -> ValidationResult:
    """Ensure temperature is within the valid LLM range [0.0, 2.0]."""
    result = ValidationResult(valid=True)

    if not (0.0 <= temperature <= 2.0):
        result.add_error(
            f"Temperature must be between 0.0 and 2.0 (got {temperature})."
        )

    if temperature > 1.0:
        result.add_warning(
            "High temperature (>1.0) may produce inconsistent or unpredictable code."
        )

    return result


# ── Instruction validation ────────────────────────────────────────────────────

def validate_instruction(instruction: str) -> ValidationResult:
    """Validate a natural-language improvement instruction."""
    result = ValidationResult(valid=True)
    text   = instruction.strip()

    if not text:
        result.add_error("Instruction must not be empty.")
        return result

    if len(text) < 5:
        result.add_error(
            f"Instruction is too short ({len(text)} chars). "
            "Please describe what you want changed."
        )

    return result
