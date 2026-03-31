"""
utils/cost_estimator.py  –  ForgeAI pre-flight token & cost estimator

Before a job reaches the LLM, estimate how many tokens the prompt will
consume and what it will cost.  ForgeAI shows this estimate in the CLI
and can surface it via the API so users avoid surprise bills.

Token count heuristic: len(text) / 4  (industry-standard approximation).
For exact counts, use tiktoken — this module deliberately avoids that
dependency so it stays zero-cost to import.

Pricing table: USD per 1 000 tokens (input cost, output cost).
Update this table when model pricing changes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple


# ── Pricing table ─────────────────────────────────────────────────────────────
# Format: "model-name": (input_cost_per_1k, output_cost_per_1k)  in USD

_PRICING: Dict[str, Tuple[float, float]] = {
    # OpenAI
    "gpt-4-turbo":     (0.01,    0.03),
    "gpt-4o":          (0.005,   0.015),
    "gpt-4o-mini":     (0.00015, 0.0006),
    "gpt-3.5-turbo":   (0.001,   0.002),
    # Anthropic
    "claude-3-opus":   (0.015,   0.075),
    "claude-3-sonnet": (0.003,   0.015),
    "claude-3-haiku":  (0.00025, 0.00125),
}

# Default assumed output length when not specified
_DEFAULT_COMPLETION_TOKENS = 2_000


# ── Result dataclass ──────────────────────────────────────────────────────────

@dataclass
class CostEstimate:
    model:                       str
    estimated_prompt_tokens:     int
    estimated_completion_tokens: int
    estimated_total_tokens:      int
    estimated_cost_usd:          float
    pricing_available:           bool


# ── Public API ────────────────────────────────────────────────────────────────

def estimate(
    prompt: str,
    model: str,
    expected_completion_tokens: int = _DEFAULT_COMPLETION_TOKENS,
) -> CostEstimate:
    """
    Return a rough pre-flight cost estimate for the given prompt and model.

    Parameters
    ----------
    prompt : str
        The full prompt text that will be sent to the LLM.
    model : str
        LLM model identifier (e.g. "gpt-4-turbo", "claude-3-sonnet").
    expected_completion_tokens : int
        Assumed output length.  Default is 2 000 — conservative for
        a typical ForgeAI generation job.

    Returns
    -------
    CostEstimate
        .estimated_cost_usd is 0.0 when the model is not in the pricing table.
        .pricing_available is False in that case.
    """
    prompt_tokens = max(1, len(prompt) // 4)
    total_tokens  = prompt_tokens + expected_completion_tokens

    pricing = _PRICING.get(model.lower())
    pricing_available = pricing is not None

    if pricing_available:
        input_cost  = (prompt_tokens              / 1_000) * pricing[0]
        output_cost = (expected_completion_tokens / 1_000) * pricing[1]
        cost_usd    = round(input_cost + output_cost, 6)
    else:
        cost_usd = 0.0

    return CostEstimate(
        model=model,
        estimated_prompt_tokens=prompt_tokens,
        estimated_completion_tokens=expected_completion_tokens,
        estimated_total_tokens=total_tokens,
        estimated_cost_usd=cost_usd,
        pricing_available=pricing_available,
    )
