"""gb CLI — typer-based.

This is the user-facing surface for everything that isn't MCP. The CLI shape is
locked in PLAN.md § 10. Adding new commands requires a PLAN update.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from gb import __version__
from gb.config import GB_HOME, Config

app = typer.Typer(
    name="gb",
    help="Local-first context layer that makes your git history queryable in the AI you already use.",
    no_args_is_help=True,
    add_completion=False,
)


@app.command()
def version() -> None:
    """Print the gb version."""
    typer.echo(f"gb {__version__}")


@app.command()
def status() -> None:
    """Show registered repos and indexer state."""
    cfg = Config.load()
    typer.echo(f"gb home:       {GB_HOME}")
    typer.echo(f"registered:    {len(cfg.repos)} repo(s)")
    for p in cfg.repos:
        marker = "✓" if p.exists() else "✗ (missing)"
        typer.echo(f"  {marker} {p}")
    typer.echo("")
    typer.echo("indexer:       not yet implemented (session 2)")
    typer.echo("retrieval:     not yet implemented (session 3)")
    typer.echo("mcp:           not yet implemented (session 4)")


@app.command()
def init(
    repo_path: Annotated[
        Path,
        typer.Argument(help="Absolute or relative path to a git repo."),
    ],
) -> None:
    """Register a repo for indexing."""
    repo_path = repo_path.resolve()

    if not repo_path.exists():
        typer.secho(f"error: {repo_path} does not exist", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)
    if not (repo_path / ".git").exists():
        typer.secho(
            f"error: {repo_path} is not a git repository (no .git/ found)",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(1)

    cfg = Config.load()
    if repo_path in cfg.repos:
        typer.echo(f"already registered: {repo_path}")
        return
    cfg.repos.append(repo_path)
    cfg.save()
    typer.secho(f"registered: {repo_path}", fg=typer.colors.GREEN)
    typer.echo("\nNext: run `gb index` to backfill commits (session 2 lands the indexer).")


@app.command()
def deinit(
    repo_path: Annotated[
        Path,
        typer.Argument(help="Path of a previously registered repo."),
    ],
) -> None:
    """Unregister a repo. Does not delete data already indexed for it."""
    repo_path = repo_path.resolve()
    cfg = Config.load()
    if repo_path not in cfg.repos:
        typer.echo(f"not registered: {repo_path}")
        raise typer.Exit(1)
    cfg.repos.remove(repo_path)
    cfg.save()
    typer.secho(f"unregistered: {repo_path}", fg=typer.colors.GREEN)


@app.command()
def index(
    full: Annotated[
        bool,
        typer.Option("--full", help="Re-index from scratch (drops existing rows)."),
    ] = False,
) -> None:
    """Backfill / refresh commits for all registered repos."""
    typer.secho("not yet implemented (session 2)", fg=typer.colors.YELLOW, err=True)
    typer.echo(f"would index: {full=}")
    raise typer.Exit(2)


@app.command()
def ask(
    query: Annotated[str, typer.Argument(help="Free-text question.")],
) -> None:
    """Search local commits and print ranked results.

    v1: prints raw commit metadata for the top hits. The user's Claude (via MCP)
    is the preferred way to get a synthesized answer; this CLI command is for
    terminal-only workflows.
    """
    typer.secho("not yet implemented (session 3)", fg=typer.colors.YELLOW, err=True)
    typer.echo(f"would ask: {query!r}")
    raise typer.Exit(2)


@app.command()
def mcp(
    print_config: Annotated[
        bool,
        typer.Option(
            "--print-config",
            help="Print the Claude Desktop config snippet and exit.",
        ),
    ] = False,
) -> None:
    """Run the MCP server on stdio (used by Claude Desktop / Code)."""
    from gb.mcp_server import print_claude_desktop_config

    if print_config:
        print_claude_desktop_config()
        return

    typer.secho("not yet implemented (session 4)", fg=typer.colors.YELLOW, err=True)
    typer.echo("Run `gb mcp --print-config` to see the Claude Desktop snippet.")
    raise typer.Exit(2)


if __name__ == "__main__":
    app()
