"""
tests/test_rate_limiter.py  –  ForgeAI rate limiter unit tests

Tests the sliding-window RateLimiter in services/rate_limiter.py.
Zero I/O, zero network — completes in <1 second.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import time

import pytest
from services.rate_limiter import RateLimiter


@pytest.fixture
def limiter() -> RateLimiter:
    """Fresh 5-requests-per-10-seconds limiter for each test."""
    return RateLimiter(max_requests=5, window_seconds=10)


class TestAllowed:

    def test_first_request_is_allowed(self, limiter):
        assert limiter.is_allowed("user-1") is True

    def test_requests_up_to_limit_are_allowed(self, limiter):
        for _ in range(5):
            assert limiter.is_allowed("user-1") is True

    def test_request_over_limit_is_rejected(self, limiter):
        for _ in range(5):
            limiter.is_allowed("user-1")
        assert limiter.is_allowed("user-1") is False

    def test_different_keys_are_independent(self, limiter):
        for _ in range(5):
            limiter.is_allowed("user-a")
        # user-a is exhausted but user-b is fresh
        assert limiter.is_allowed("user-b") is True

    def test_remaining_decrements(self, limiter):
        status = limiter.check("user-1")
        assert status.remaining == 4  # 5 max, 1 used

        limiter.check("user-1")
        status = limiter.check("user-1")
        assert status.remaining == 2

    def test_remaining_is_zero_when_limit_hit(self, limiter):
        for _ in range(5):
            limiter.check("user-1")
        status = limiter.check("user-1")
        assert status.remaining == 0
        assert status.allowed is False

    def test_reset_clears_state(self, limiter):
        for _ in range(5):
            limiter.is_allowed("user-1")
        assert limiter.is_allowed("user-1") is False

        limiter.reset("user-1")
        assert limiter.is_allowed("user-1") is True

    def test_reset_all_clears_all_keys(self, limiter):
        for _ in range(5):
            limiter.is_allowed("user-a")
            limiter.is_allowed("user-b")

        limiter.reset_all()
        assert limiter.is_allowed("user-a") is True
        assert limiter.is_allowed("user-b") is True


class TestStatus:

    def test_check_returns_reset_in_seconds(self, limiter):
        status = limiter.check("user-1")
        assert status.reset_in_seconds > 0

    def test_rejected_status_has_reset_time(self, limiter):
        for _ in range(5):
            limiter.check("user-1")
        status = limiter.check("user-1")
        assert status.allowed is False
        assert status.reset_in_seconds >= 0


class TestInit:

    def test_invalid_max_requests_raises(self):
        with pytest.raises(ValueError, match="max_requests"):
            RateLimiter(max_requests=0, window_seconds=60)

    def test_invalid_window_raises(self):
        with pytest.raises(ValueError, match="window_seconds"):
            RateLimiter(max_requests=10, window_seconds=0)
