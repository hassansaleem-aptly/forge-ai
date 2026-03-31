"""
tests/test_prompt_enhancer.py  –  ForgeAI prompt enhancer unit tests

All tests are pure logic — zero LLM calls, zero network, runs in <10ms.
"""

from __future__ import annotations

import pytest
from utils.prompt_enhancer import enhance, summarize_stack


class TestEnhance:

    def test_no_keywords_nothing_injected(self):
        result = enhance("Build a simple calculator.")
        assert result.detected_stack == []
        assert result.hints_added == []

    def test_fastapi_detected_and_hint_injected(self):
        result = enhance("Build a REST API using FastAPI with a database.")
        assert "fastapi" in result.detected_stack
        assert any("FastAPI" in h for h in result.hints_added)
        assert "async route handlers" in result.enhanced

    def test_react_detected(self):
        result = enhance("Create a React dashboard with charts.")
        assert "react" in result.detected_stack
        assert result.was_modified is True

    def test_multiple_stack_detected(self):
        result = enhance("Build a FastAPI backend with a React frontend.")
        assert "fastapi" in result.detected_stack
        assert "react"   in result.detected_stack
        assert len(result.hints_added) == 2

    def test_postgres_alias_detected(self):
        result = enhance("Use PostgreSQL for storage.")
        assert any("postgres" in kw for kw in result.detected_stack)

    def test_ambiguous_word_stuff_removed(self):
        result = enhance("Build stuff for the API.")
        assert "stuff" not in result.enhanced

    def test_ambiguous_word_things_removed(self):
        result = enhance("Do things with the database.")
        assert "things" not in result.enhanced

    def test_period_appended_when_missing(self):
        result = enhance("Build a todo app")
        assert result.enhanced.strip().split("\n")[0].endswith(".")

    def test_period_not_doubled(self):
        result = enhance("Build a todo app.")
        first_line = result.enhanced.strip().split("\n")[0]
        assert not first_line.endswith("..")

    def test_original_string_never_mutated(self):
        original = "Build something with FastAPI."
        result = enhance(original)
        assert result.original == original

    def test_empty_ish_prompt_gets_period(self):
        result = enhance("Build an app")
        assert "." in result.enhanced

    def test_was_modified_true_when_changed(self):
        result = enhance("Build a FastAPI app")
        assert result.was_modified is True

    def test_was_modified_false_when_no_keywords_and_has_period(self):
        # A prompt with no keywords and already ending in "." may not change
        # (only period + ambiguous phrases would change it)
        result = enhance("Build a calculator.")
        # No stack keywords → no hints added; only ambiguous-word cleanup runs
        # "calculator." has no ambiguous words, so was_modified should be False
        assert result.was_modified is False


class TestSummarizeStack:

    def test_empty_returns_unspecified(self):
        assert summarize_stack([]) == "unspecified"

    def test_single_item(self):
        assert summarize_stack(["fastapi"]) == "fastapi"

    def test_multiple_items_joined_with_plus(self):
        result = summarize_stack(["fastapi", "react"])
        assert "fastapi" in result
        assert "react"   in result
        assert "+"       in result
