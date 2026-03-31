"""
cli.py  –  ForgeAI command-line interface

Three commands:
  fai generate <project>   Generate or improve a project
  fai cost     <project>   Show token/cost estimate without running
  fai serve                Launch the ForgeAI REST API server

The original code_forge pipeline is preserved unchanged.
This CLI wraps it with cost estimation, prompt enhancement, and Rich output.
"""

from __future__ import annotations

import os
from pathlib import Path

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from utils.cost_estimator import estimate, CostEstimate
from utils.prompt_enhancer import enhance, summarize_stack

load_dotenv()

app = typer.Typer(
    name="fai",
    help="ForgeAI — AI-powered code generation engine.",
    add_completion=False,
    no_args_is_help=True,
)
console = Console()


# ── generate ──────────────────────────────────────────────────────────────────

@app.command()
def generate(
    project_path: str = typer.Argument(
        ..., help="Path to the project folder (must contain a 'prompt' file)."
    ),
    model: str = typer.Option(
        "gpt-4-turbo", "--model", "-m", help="LLM model identifier."
    ),
    temperature: float = typer.Option(0.1, "--temperature", "-t"),
    improve: bool = typer.Option(
        False, "--improve", "-i", help="Improve existing code instead of generating."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Show cost estimate only — no LLM call."
    ),
    enhance_prompt: bool = typer.Option(
        True,
        "--enhance/--no-enhance",
        help="Auto-enrich prompt with stack-specific hints before sending.",
    ),
    step_mode: str = typer.Option(
        "default",
        "--steps",
        help="Step set: default | lite | clarify | self_heal",
    ),
):
    """
    Generate a new project or improve an existing one using AI.

    The project folder must contain a plain-text file named 'prompt'
    describing what you want ForgeAI to build.

    \b
    Examples:
      fai generate projects/my-api
      fai generate projects/my-api --model gpt-4o --dry-run
      fai generate projects/my-api --improve
    """
    path        = Path(project_path)
    prompt_file = path / "prompt"

    if not prompt_file.exists():
        rprint(f"[red]✗ No prompt file found at[/red] {prompt_file}")
        rprint(
            "[dim]Create a file called[/dim] [bold]prompt[/bold] "
            "[dim]in your project folder with a plain-English description.[/dim]"
        )
        raise typer.Exit(1)

    raw_prompt = prompt_file.read_text(encoding="utf-8").strip()

    # ── Prompt enhancement ────────────────────────────────────────────────────
    if enhance_prompt:
        enhanced = enhance(raw_prompt)
        if enhanced.was_modified:
            console.print(
                Panel(
                    f"[bold cyan]Detected stack:[/bold cyan]  "
                    f"{summarize_stack(enhanced.detected_stack)}\n"
                    f"[dim]Injected {len(enhanced.hints_added)} "
                    f"framework hint(s) into the prompt[/dim]",
                    title="[bold]🔍 Prompt Enhancer[/bold]",
                    border_style="cyan",
                )
            )
        prompt_to_use = enhanced.enhanced
    else:
        prompt_to_use = raw_prompt

    # ── Cost estimate ─────────────────────────────────────────────────────────
    est = estimate(prompt_to_use, model)
    _print_cost_table(est)

    if dry_run:
        rprint("\n[yellow]Dry run — stopping before LLM call.[/yellow]")
        raise typer.Exit(0)

    # ── Confirm if cost is significant ────────────────────────────────────────
    if est.estimated_cost_usd > 0.10:
        confirmed = typer.confirm(
            f"\nEstimated cost is ${est.estimated_cost_usd:.4f}. Continue?"
        )
        if not confirmed:
            rprint("[yellow]Cancelled.[/yellow]")
            raise typer.Exit(0)

    # ── Delegate to original code_forge pipeline ──────────────────────────────
    # The original CLI is preserved in code_forge/applications/cli/main.py.
    # We call it directly so all step modes, self-heal, and git staging work.
    from code_forge.applications.cli.main import app as _original_app

    args = [project_path, "--model", model, "--temperature", str(temperature)]
    if improve:
        args.append("--improve")
    if step_mode == "lite":
        args.append("--lite_mode")
    elif step_mode == "clarify":
        args.append("--clarify_mode")
    elif step_mode == "self_heal":
        args.append("--self_heal_mode")

    rprint(f"\n[bold green]⚡ ForgeAI is running...[/bold green]\n")
    _original_app(args, standalone_mode=False)


# ── cost ──────────────────────────────────────────────────────────────────────

@app.command()
def cost(
    project_path: str = typer.Argument(
        ..., help="Path to project folder containing a 'prompt' file."
    ),
    model: str = typer.Option("gpt-4-turbo", "--model", "-m"),
):
    """
    Show a token and cost estimate for a prompt — no LLM call made.

    \b
    Example:
      fai cost projects/my-api --model claude-3-sonnet
    """
    prompt_file = Path(project_path) / "prompt"
    if not prompt_file.exists():
        rprint(f"[red]✗ No prompt file at[/red] {prompt_file}")
        raise typer.Exit(1)

    raw   = prompt_file.read_text(encoding="utf-8").strip()
    text  = enhance(raw).enhanced
    est   = estimate(text, model)
    _print_cost_table(est)


# ── serve ─────────────────────────────────────────────────────────────────────

@app.command()
def serve(
    host: str    = typer.Option("0.0.0.0", "--host"),
    port: int    = typer.Option(8000, "--port", "-p"),
    reload: bool = typer.Option(False, "--reload", help="Hot-reload for development."),
    workers: int = typer.Option(1, "--workers", "-w", help="Number of worker processes."),
):
    """
    Launch the ForgeAI REST API server.

    \b
    Examples:
      fai serve
      fai serve --port 9000 --reload
      fai serve --workers 4

    API docs available at http://localhost:<port>/docs
    """
    _warn_if_no_keys()

    display_host = "localhost" if host == "0.0.0.0" else host
    console.print(
        Panel(
            f"[bold]Host    :[/bold]  {host}\n"
            f"[bold]Port    :[/bold]  {port}\n"
            f"[bold]Docs    :[/bold]  http://{display_host}:{port}/docs\n"
            f"[bold]Reload  :[/bold]  {reload}\n"
            f"[bold]Workers :[/bold]  {workers if not reload else 1}",
            title="[bold green]⚡ ForgeAI API Server[/bold green]",
            border_style="green",
        )
    )

    import uvicorn

    uvicorn.run(
        "api.app:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers if not reload else 1,
        log_level="info",
    )


# ── Helpers ───────────────────────────────────────────────────────────────────

def _print_cost_table(est: CostEstimate) -> None:
    table = Table(title="💰 Pre-flight Estimate", show_header=True, header_style="bold")
    table.add_column("Metric",  style="dim", min_width=28)
    table.add_column("Value",   justify="right")

    table.add_row("Model",                    est.model)
    table.add_row("Est. prompt tokens",       f"{est.estimated_prompt_tokens:,}")
    table.add_row("Est. completion tokens",   f"{est.estimated_completion_tokens:,}")
    table.add_row("Est. total tokens",        f"{est.estimated_total_tokens:,}")
    table.add_row(
        "Est. cost (USD)",
        f"[bold]${est.estimated_cost_usd:.5f}[/bold]"
        if est.pricing_available
        else "[dim]not available for this model[/dim]",
    )
    console.print(table)


def _warn_if_no_keys() -> None:
    keys = ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "AZURE_OPENAI_API_KEY"]
    if not any(os.getenv(k) for k in keys):
        rprint(
            "[yellow]⚠  No API keys found in environment.[/yellow]\n"
            "[dim]Set OPENAI_API_KEY (or ANTHROPIC_API_KEY) before making requests.[/dim]"
        )


if __name__ == "__main__":
    app()
