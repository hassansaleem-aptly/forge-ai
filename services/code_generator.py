"""
services/code_generator.py  –  ForgeAI core generation & improvement service

This is the engine of ForgeAI.  It wraps the original code_forge CLI pipeline
into a clean, stateless service callable from:
  - the FastAPI routers  (via background tasks)
  - the CLI entry point  (cli.py)
  - tests               (zero side-effects when mocked)
  - future integrations  (GitHub Actions, webhooks, VS Code extension)

Key improvements over the original CLI-only approach:
  1. Language detection on every generated file
  2. Structured TokenStats returned to the caller
  3. Context injection — seed existing files into the improve prompt
  4. Clean error surface — raises ForgeAIError instead of calling sys.exit()
  5. Uses tempfile.TemporaryDirectory so no manual disk cleanup is needed
"""

from __future__ import annotations

import logging
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

from models.schemas import GeneratedFile, StepMode, TokenStats

logger = logging.getLogger(__name__)


# ── Custom exception ──────────────────────────────────────────────────────────

class ForgeAIError(Exception):
    """Raised when ForgeAI code generation or improvement fails."""


# ── Language detection ────────────────────────────────────────────────────────

_EXT_TO_LANG: Dict[str, str] = {
    ".py":         "python",
    ".js":         "javascript",
    ".ts":         "typescript",
    ".jsx":        "jsx",
    ".tsx":        "tsx",
    ".go":         "go",
    ".rs":         "rust",
    ".java":       "java",
    ".cpp":        "cpp",
    ".c":          "c",
    ".cs":         "csharp",
    ".rb":         "ruby",
    ".php":        "php",
    ".sh":         "bash",
    ".yml":        "yaml",
    ".yaml":       "yaml",
    ".toml":       "toml",
    ".json":       "json",
    ".html":       "html",
    ".css":        "css",
    ".md":         "markdown",
    ".sql":        "sql",
    ".tf":         "terraform",
    ".dockerfile": "dockerfile",
}


def _detect_language(filename: str) -> str:
    """Return a language tag from a filename's extension."""
    name = Path(filename).name.lower()
    if name == "dockerfile":
        return "dockerfile"
    return _EXT_TO_LANG.get(Path(filename).suffix.lower(), "text")


def _to_generated_files(files_dict: Dict[str, str]) -> List[GeneratedFile]:
    """Convert a raw {filename: content} dict to a sorted list of GeneratedFile."""
    return sorted(
        [
            GeneratedFile(
                filename=filename,
                content=content,
                language=_detect_language(filename),
                line_count=content.count("\n") + 1 if content else 0,
            )
            for filename, content in files_dict.items()
        ],
        key=lambda f: f.filename,
    )


# ── Service ───────────────────────────────────────────────────────────────────

class CodeGeneratorService:
    """
    Stateless service that wraps the ForgeAI AI + step pipeline.

    Create one instance per request — it holds no shared state.

    Usage
    -----
    service = CodeGeneratorService({"model_name": "gpt-4-turbo", "temperature": 0.1})
    files, stats = service.generate("Build a FastAPI todo API")
    """

    def __init__(self, ai_config: dict):
        """
        Parameters
        ----------
        ai_config : dict
            Accepted keys: model_name, temperature, azure_endpoint, provider.
        """
        self.ai_config = ai_config

    # ── Public API ────────────────────────────────────────────────────────────

    def generate(
        self,
        prompt: str,
        step_mode: StepMode = StepMode.DEFAULT,
        context_files: Optional[Dict[str, str]] = None,
        preprompts_path: Optional[Path] = None,
    ) -> tuple[List[GeneratedFile], TokenStats]:
        """
        Generate a new project from a natural-language prompt.

        Returns
        -------
        (list[GeneratedFile], TokenStats)
        """
        from code_forge.core.ai import AI
        from code_forge.core.default.disk_memory import DiskMemory
        from code_forge.core.default.steps import gen_code
        from code_forge.core.preprompts_holder import PrepromptsHolder
        from code_forge.core.prompt import Prompt

        ai = self._build_ai()

        with tempfile.TemporaryDirectory() as tmpdir:
            memory = DiskMemory(Path(tmpdir) / "memory")
            preprompts_holder = PrepromptsHolder(
                preprompts_path or _default_preprompts_path()
            )
            try:
                files_dict = gen_code(
                    ai, Prompt(prompt), memory, preprompts_holder
                )
            except Exception as exc:
                logger.exception("ForgeAI gen_code failed")
                raise ForgeAIError(f"Code generation failed: {exc}") from exc

        return _to_generated_files(files_dict), _extract_token_stats(ai)

    def improve(
        self,
        instruction: str,
        existing_files: Dict[str, str],
        diff_timeout: int = 3,
        preprompts_path: Optional[Path] = None,
    ) -> tuple[List[GeneratedFile], TokenStats, List[str]]:
        """
        Improve an existing set of files using a natural-language instruction.

        Returns
        -------
        (list[GeneratedFile], TokenStats, list[changed_filenames])
        """
        from code_forge.core.default.disk_memory import DiskMemory
        from code_forge.core.default.steps import improve_fn
        from code_forge.core.files_dict import FilesDict
        from code_forge.core.preprompts_holder import PrepromptsHolder
        from code_forge.core.prompt import Prompt

        ai = self._build_ai()

        with tempfile.TemporaryDirectory() as tmpdir:
            memory = DiskMemory(Path(tmpdir) / "memory")
            preprompts_holder = PrepromptsHolder(
                preprompts_path or _default_preprompts_path()
            )
            try:
                updated_dict = improve_fn(
                    ai,
                    Prompt(instruction),
                    FilesDict(existing_files),
                    memory,
                    preprompts_holder,
                    diff_timeout=diff_timeout,
                )
            except Exception as exc:
                logger.exception("ForgeAI improve_fn failed")
                raise ForgeAIError(f"Improvement failed: {exc}") from exc

        changed = [
            fname
            for fname, content in updated_dict.items()
            if existing_files.get(fname) != content
        ]
        return _to_generated_files(updated_dict), _extract_token_stats(ai), changed

    # ── Private helpers ───────────────────────────────────────────────────────

    def _build_ai(self):
        """Construct the AI object from the stored config."""
        from code_forge.core.ai import AI

        return AI(
            model_name=self.ai_config.get("model_name", "gpt-4-turbo"),
            temperature=self.ai_config.get("temperature", 0.1),
            azure_endpoint=self.ai_config.get("azure_endpoint"),
        )


# ── Module helpers ────────────────────────────────────────────────────────────

def _default_preprompts_path() -> Path:
    from code_forge.core.default.paths import PREPROMPTS_PATH
    return PREPROMPTS_PATH


def _extract_token_stats(ai) -> TokenStats:
    """Pull token usage from the AI object's usage log."""
    try:
        log = ai.token_usage_log
        total = log.total_tokens()
        cost = log.usage_cost() if log.is_openai_model() else 0.0
        return TokenStats(
            total_tokens=total,
            estimated_cost_usd=float(cost) if cost else 0.0,
        )
    except Exception:
        return TokenStats()
