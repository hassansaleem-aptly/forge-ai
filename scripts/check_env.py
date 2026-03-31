#!/usr/bin/env python3
"""
scripts/check_env.py  –  ForgeAI environment pre-flight checker

Run this before starting ForgeAI to verify your environment is
correctly configured — API keys, Python version, and dependencies.

Usage:
    python scripts/check_env.py

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import importlib
import os
import sys


def _ok(msg: str) -> None:
    print(f"  \033[32m✓\033[0m  {msg}")


def _warn(msg: str) -> None:
    print(f"  \033[33m⚠\033[0m  {msg}")


def _fail(msg: str) -> None:
    print(f"  \033[31m✗\033[0m  {msg}")


def _header(title: str) -> None:
    print(f"\n\033[1m{title}\033[0m")
    print("─" * 50)


def check_python_version() -> bool:
    _header("Python Version")
    major, minor = sys.version_info[:2]
    version_str  = f"{major}.{minor}.{sys.version_info[2]}"
    if major == 3 and 10 <= minor <= 12:
        _ok(f"Python {version_str} — supported")
        return True
    else:
        _fail(f"Python {version_str} — ForgeAI requires Python 3.10–3.12")
        return False


def check_api_keys() -> bool:
    _header("API Keys")
    keys = {
        "OPENAI_API_KEY":       "OpenAI",
        "ANTHROPIC_API_KEY":    "Anthropic Claude",
        "AZURE_OPENAI_API_KEY": "Azure OpenAI",
    }
    found = False
    for env_var, provider in keys.items():
        value = os.getenv(env_var, "")
        if value and len(value) > 10:
            _ok(f"{env_var} is set — {provider} available")
            found = True
        else:
            _warn(f"{env_var} not set — {provider} unavailable")

    if not found:
        _fail("No API keys found. Set at least one in .env before running ForgeAI.")
    return found


def check_dependencies() -> bool:
    _header("Required Dependencies")
    packages = [
        ("fastapi",    "FastAPI"),
        ("uvicorn",    "Uvicorn"),
        ("pydantic",   "Pydantic"),
        ("langchain",  "LangChain"),
        ("openai",     "OpenAI"),
        ("typer",      "Typer"),
        ("rich",       "Rich"),
        ("dotenv",     "python-dotenv"),
        ("tiktoken",   "tiktoken"),
    ]
    all_ok = True
    for module, display in packages:
        try:
            importlib.import_module(module)
            _ok(f"{display}")
        except ImportError:
            _fail(f"{display} — not installed (run: poetry install)")
            all_ok = False
    return all_ok


def check_env_file() -> None:
    _header(".env File")
    if os.path.exists(".env"):
        _ok(".env file found")
    else:
        _warn(".env not found — copy .env.template to .env and fill in your keys")


def main() -> None:
    print("\n\033[1m⚡ ForgeAI Environment Check\033[0m")
    print("=" * 50)

    python_ok = check_python_version()
    check_env_file()
    keys_ok   = check_api_keys()
    deps_ok   = check_dependencies()

    print("\n" + "=" * 50)
    if python_ok and keys_ok and deps_ok:
        print("\033[32m\n✅ All checks passed — ForgeAI is ready to run!\033[0m\n")
        sys.exit(0)
    else:
        print("\033[31m\n❌ Some checks failed — fix the issues above before running ForgeAI.\033[0m\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
