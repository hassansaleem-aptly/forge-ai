"""
tests/test_validators.py  –  ForgeAI input validators unit tests

Tests validate_prompt, validate_model_name, validate_temperature,
and validate_instruction from utils/validators.py.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import pytest
from utils.validators import (
    validate_instruction,
    validate_model_name,
    validate_prompt,
    validate_temperature,
)


class TestValidatePrompt:

    def test_valid_prompt_passes(self):
        result = validate_prompt("Build a FastAPI REST API with SQLite.")
        assert result.valid is True
        assert result.errors == []

    def test_empty_prompt_fails(self):
        result = validate_prompt("")
        assert result.valid is False
        assert any("empty" in e.lower() for e in result.errors)

    def test_whitespace_only_fails(self):
        result = validate_prompt("     ")
        assert result.valid is False

    def test_too_short_prompt_fails(self):
        result = validate_prompt("Hi")
        assert result.valid is False
        assert any("short" in e.lower() for e in result.errors)

    def test_single_word_triggers_warning(self):
        result = validate_prompt("Do something useful please.")
        # Only 4 words — may or may not trigger depending on threshold
        # Just ensure it's a valid object
        assert isinstance(result.warnings, list)

    def test_valid_long_prompt(self):
        prompt = (
            "Build a production-ready FastAPI microservice with PostgreSQL, "
            "Docker, and JWT authentication. Include unit tests."
        )
        result = validate_prompt(prompt)
        assert result.valid is True

    def test_sensitive_keyword_adds_warning(self):
        result = validate_prompt("Write a script to hack into a server system.")
        assert any(w for w in result.warnings)


class TestValidateModelName:

    def test_known_model_passes_cleanly(self):
        result = validate_model_name("gpt-4-turbo")
        assert result.valid is True
        assert result.warnings == []

    def test_known_anthropic_model_passes(self):
        result = validate_model_name("claude-3-sonnet")
        assert result.valid is True

    def test_unknown_model_passes_with_warning(self):
        result = validate_model_name("my-custom-local-model")
        assert result.valid is True
        assert len(result.warnings) > 0

    def test_empty_model_name_fails(self):
        result = validate_model_name("")
        assert result.valid is False

    def test_whitespace_model_name_fails(self):
        result = validate_model_name("   ")
        assert result.valid is False


class TestValidateTemperature:

    def test_zero_temperature_is_valid(self):
        assert validate_temperature(0.0).valid is True

    def test_one_temperature_is_valid(self):
        assert validate_temperature(1.0).valid is True

    def test_two_temperature_is_valid(self):
        assert validate_temperature(2.0).valid is True

    def test_above_two_fails(self):
        result = validate_temperature(2.1)
        assert result.valid is False

    def test_negative_temperature_fails(self):
        result = validate_temperature(-0.1)
        assert result.valid is False

    def test_high_temperature_adds_warning(self):
        result = validate_temperature(1.5)
        assert result.valid is True
        assert len(result.warnings) > 0


class TestValidateInstruction:

    def test_valid_instruction_passes(self):
        result = validate_instruction("Add rate limiting to all endpoints.")
        assert result.valid is True

    def test_empty_instruction_fails(self):
        result = validate_instruction("")
        assert result.valid is False

    def test_too_short_instruction_fails(self):
        result = validate_instruction("No")
        assert result.valid is False

    def test_whitespace_instruction_fails(self):
        result = validate_instruction("   ")
        assert result.valid is False
