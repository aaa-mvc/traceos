"""`experiment config` — configuration management."""

from pathlib import Path
from typing import Annotated, Optional

import typer

config_app = typer.Typer(help="Manage configuration.", no_args_is_help=True)


@config_app.command(name="show")
def config_show(
    path_only: Annotated[
        bool,
        typer.Option("--path", help="Show config file path only."),
    ] = False,
):
    """Show current configuration."""
    if path_only:
        typer.echo("[Sprint 1 stub] No config file initialized. Run 'experiment config init'.")
    else:
        typer.echo("[Sprint 1 stub] experiment config show")
        typer.echo("  Config file: not initialized (stub).")


@config_app.command(name="init")
def config_init(
    dir: Annotated[
        Optional[Path],
        typer.Option("--dir", help="Project directory to initialize."),
    ] = None,
):
    """Initialize a TraceOS project directory."""
    target = dir or Path.cwd()
    typer.echo(f"[Sprint 1 stub] experiment config init --dir {target}")


@config_app.command(name="validate")
def config_validate(
    config: Annotated[
        Path,
        typer.Argument(help="Path to experiment config YAML."),
    ],
):
    """Validate a config YAML against RFC-0001 schema."""
    typer.echo(f"[Sprint 1 stub] experiment config validate {config}")
    if not config.exists():
        typer.echo(f"  ERROR: file not found: {config}")
        raise typer.Exit(code=3)
    typer.echo("  Validating against RFC-0001 schema... (stub)")
