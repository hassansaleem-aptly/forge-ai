"""
utils/logger.py  –  ForgeAI structured logging setup

Configures a consistent logging format across the entire application.
Supports both human-readable (dev) and JSON (production) output modes,
controlled by the LOG_FORMAT environment variable.

Usage:
    from utils.logger import get_logger
    logger = get_logger(__name__)
    logger.info("Session created", extra={"session_id": sid, "model": model})

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from typing import Any, Dict, MutableMapping, Optional, Tuple


# ── JSON log formatter ────────────────────────────────────────────────────────

class JSONFormatter(logging.Formatter):
    """
    Emit each log record as a single-line JSON object.

    Fields emitted:
        timestamp   — ISO-8601 UTC string
        level       — DEBUG / INFO / WARNING / ERROR / CRITICAL
        logger      — dotted logger name
        message     — the formatted log message
        **extra     — any extra fields passed to the logger call
    """

    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
            "level":     record.levelname,
            "logger":    record.name,
            "message":   record.getMessage(),
        }

        # Attach any extra fields (e.g. session_id, model, latency_ms)
        skip = {
            "name", "msg", "args", "levelname", "levelno", "pathname",
            "filename", "module", "exc_info", "exc_text", "stack_info",
            "lineno", "funcName", "created", "msecs", "relativeCreated",
            "thread", "threadName", "processName", "process", "message",
            "taskName",
        }
        for key, value in record.__dict__.items():
            if key not in skip:
                payload[key] = value

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)


# ── Human-readable formatter (dev) ────────────────────────────────────────────

_DEV_FORMAT = (
    "%(asctime)s  %(levelname)-8s  %(name)-30s  %(message)s"
)


# ── Setup function ────────────────────────────────────────────────────────────

def setup_logging(
    level: str = "INFO",
    fmt: str = "text",            # "text" | "json"
    stream=None,
) -> None:
    """
    Configure root logger for the ForgeAI application.

    Call once at application startup (e.g. in api/app.py or cli.py).

    Parameters
    ----------
    level : str
        Log level — DEBUG, INFO, WARNING, ERROR, CRITICAL.
    fmt : str
        "text" for human-readable output (default in dev).
        "json" for structured JSON output (recommended in production).
    stream : IO
        Output stream. Defaults to sys.stdout.
    """
    stream = stream or sys.stdout
    level_int = getattr(logging, level.upper(), logging.INFO)

    if fmt == "json":
        formatter: logging.Formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(_DEV_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")

    handler = logging.StreamHandler(stream)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(level_int)

    # Remove any existing handlers (avoids duplicate output)
    root.handlers.clear()
    root.addHandler(handler)

    # Quieten noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger.

    Preferred over `logging.getLogger(__name__)` because it enforces
    consistent naming and makes it easy to add future context.
    """
    return logging.getLogger(name)


# ── Auto-configure from environment ──────────────────────────────────────────
# This runs once at import time so any module that calls get_logger()
# immediately gets a properly formatted logger.

_log_level  = os.getenv("LOG_LEVEL",  "INFO")
_log_format = os.getenv("LOG_FORMAT", "text")   # set LOG_FORMAT=json in prod

setup_logging(level=_log_level, fmt=_log_format)
