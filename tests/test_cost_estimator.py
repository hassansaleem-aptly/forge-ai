"""
tests/test_cost_estimator.py  –  ForgeAI cost estimator unit tests

All tests are pure logic — zero LLM calls, zero network, runs in <10ms.
"""

from __future__ import annotations

import pytest
from utils.cost_estimator import estimate


class TestEstimate:

    def test_known_model_returns_nonzero_cost(self):
        result = estimate("Build a FastAPI app with auth.", "gpt-4-turbo")
        assert result.pricing_available is True
        assert result.estimated_cost_usd > 0

    def test_unknown_model_no_crash_and_zero_cost(self):
        result = estimate("Build something.", "some-future-model-xyz")
        assert result.pricing_available is False
        assert result.estimated_cost_usd == 0.0

    def test_token_approximation_heuristic(self):
        # len("x" * 40) = 40, 40 // 4 = 10 tokens
        result = estimate("x" * 40, "gpt-4-turbo")
        assert result.estimated_prompt_tokens == 10

    def test_total_equals_prompt_plus_completion(self):
        result = estimate("Short prompt.", "gpt-4o", expected_completion_tokens=1500)
        assert result.estimated_total_tokens == (
            result.estimated_prompt_tokens + 1500
        )

    def test_all_known_models_have_pricing(self):
        models = [
            "gpt-4-turbo",
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-3.5-turbo",
            "claude-3-opus",
            "claude-3-sonnet",
            "claude-3-haiku",
        ]
        for model in models:
            result = estimate("Test prompt for ForgeAI.", model)
            assert result.pricing_available, f"Missing pricing entry for '{model}'"
            assert result.estimated_cost_usd > 0, f"Expected cost > 0 for '{model}'"

    def test_longer_prompt_costs_more(self):
        short = estimate("Short.", "gpt-4-turbo")
        long  = estimate("x" * 10_000, "gpt-4-turbo")
        assert long.estimated_cost_usd > short.estimated_cost_usd

    def test_model_name_stored_in_result(self):
        result = estimate("Build something.", "gpt-4o")
        assert result.model == "gpt-4o"

    def test_minimum_one_prompt_token(self):
        # Even a 1-char prompt should give at least 1 token
        result = estimate("x", "gpt-4-turbo")
        assert result.estimated_prompt_tokens >= 1
