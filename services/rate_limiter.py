"""
services/rate_limiter.py  –  ForgeAI in-process rate limiter

A lightweight, dependency-free rate limiter using a sliding-window
token bucket per client key (e.g. IP address or API key).

Design:
- Pure Python — no Redis, no external dependencies.
- Swap for slowapi + Redis in multi-instance production deployments.
- Thread-safe via threading.Lock.

Usage (FastAPI middleware):
    from services.rate_limiter import RateLimiter

    limiter = RateLimiter(max_requests=10, window_seconds=60)

    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        key = request.client.host
        if not limiter.is_allowed(key):
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded."})
        return await call_next(request)

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Deque, Dict


@dataclass
class RateLimitStatus:
    allowed: bool
    remaining: int          # requests remaining in current window
    reset_in_seconds: float # seconds until the window resets


class RateLimiter:
    """
    Sliding-window rate limiter.

    Parameters
    ----------
    max_requests : int
        Maximum number of requests allowed per window.
    window_seconds : int
        Duration of the sliding window in seconds.
    """

    def __init__(self, max_requests: int = 60, window_seconds: int = 60):
        if max_requests < 1:
            raise ValueError("max_requests must be >= 1")
        if window_seconds < 1:
            raise ValueError("window_seconds must be >= 1")

        self.max_requests    = max_requests
        self.window_seconds  = window_seconds
        self._lock: threading.Lock = threading.Lock()
        # Maps client key → deque of request timestamps (float, epoch seconds)
        self._windows: Dict[str, Deque[float]] = defaultdict(deque)

    # ── Public API ────────────────────────────────────────────────────────────

    def is_allowed(self, key: str) -> bool:
        """Return True if the request is within the rate limit, False otherwise."""
        return self.check(key).allowed

    def check(self, key: str) -> RateLimitStatus:
        """
        Check and record a request for the given key.

        Returns a RateLimitStatus with whether the request is allowed,
        how many requests remain, and when the window resets.
        """
        now = time.monotonic()
        window_start = now - self.window_seconds

        with self._lock:
            window = self._windows[key]

            # Evict timestamps older than the window
            while window and window[0] < window_start:
                window.popleft()

            count = len(window)

            if count >= self.max_requests:
                # Window is full — reject
                oldest        = window[0]
                reset_in      = max(0.0, (oldest + self.window_seconds) - now)
                return RateLimitStatus(allowed=False, remaining=0, reset_in_seconds=reset_in)

            # Allow and record the request
            window.append(now)
            remaining = self.max_requests - len(window)
            return RateLimitStatus(
                allowed=True,
                remaining=remaining,
                reset_in_seconds=float(self.window_seconds),
            )

    def reset(self, key: str) -> None:
        """Clear all recorded requests for a given key (useful in tests)."""
        with self._lock:
            self._windows.pop(key, None)

    def reset_all(self) -> None:
        """Clear all rate limit state."""
        with self._lock:
            self._windows.clear()


# ── Module-level default limiter ─────────────────────────────────────────────
# 60 requests per minute per client — adjust for your use case.
default_limiter = RateLimiter(max_requests=60, window_seconds=60)
