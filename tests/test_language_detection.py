"""
tests/test_language_detection.py  –  ForgeAI language detection unit tests

Tests the _detect_language helper inside services/code_generator.py.
Zero side-effects — no LLM calls, no filesystem access.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import pytest
from services.code_generator import _detect_language


class TestDetectLanguage:

    # ── Common source files ──────────────────────────────────
    def test_python_file(self):
        assert _detect_language("main.py") == "python"

    def test_javascript_file(self):
        assert _detect_language("index.js") == "javascript"

    def test_typescript_file(self):
        assert _detect_language("app.ts") == "typescript"

    def test_jsx_file(self):
        assert _detect_language("Button.jsx") == "jsx"

    def test_tsx_file(self):
        assert _detect_language("Component.tsx") == "tsx"

    def test_go_file(self):
        assert _detect_language("main.go") == "go"

    def test_rust_file(self):
        assert _detect_language("lib.rs") == "rust"

    def test_java_file(self):
        assert _detect_language("App.java") == "java"

    def test_cpp_file(self):
        assert _detect_language("solver.cpp") == "cpp"

    def test_c_file(self):
        assert _detect_language("utils.c") == "c"

    def test_csharp_file(self):
        assert _detect_language("Program.cs") == "csharp"

    def test_ruby_file(self):
        assert _detect_language("app.rb") == "ruby"

    def test_php_file(self):
        assert _detect_language("index.php") == "php"

    # ── Config / infra ───────────────────────────────────────
    def test_shell_script(self):
        assert _detect_language("run.sh") == "bash"

    def test_yaml_file(self):
        assert _detect_language("config.yaml") == "yaml"

    def test_yml_file(self):
        assert _detect_language("docker-compose.yml") == "yaml"

    def test_toml_file(self):
        assert _detect_language("pyproject.toml") == "toml"

    def test_json_file(self):
        assert _detect_language("package.json") == "json"

    def test_sql_file(self):
        assert _detect_language("schema.sql") == "sql"

    def test_terraform_file(self):
        assert _detect_language("main.tf") == "terraform"

    def test_markdown_file(self):
        assert _detect_language("README.md") == "markdown"

    def test_html_file(self):
        assert _detect_language("index.html") == "html"

    def test_css_file(self):
        assert _detect_language("styles.css") == "css"

    # ── Special cases ────────────────────────────────────────
    def test_dockerfile_by_name(self):
        assert _detect_language("Dockerfile") == "dockerfile"

    def test_dockerfile_case_insensitive(self):
        assert _detect_language("dockerfile") == "dockerfile"

    def test_unknown_extension_returns_text(self):
        assert _detect_language("data.xyz") == "text"

    def test_no_extension_returns_text(self):
        assert _detect_language("Makefile") == "text"

    def test_path_with_subdirectory(self):
        assert _detect_language("src/utils/helpers.py") == "python"

    def test_uppercase_extension(self):
        # Extensions are lowercased before lookup
        assert _detect_language("SCRIPT.PY") == "python"
