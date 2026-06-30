"""`experiment train` — training only."""

from pathlib import Path
from typing import Annotated, Optional

import typer


def train_cmd(
    config: Annotated[
        Path,
        typer.Argument(help="Path to experiment config YAML."),
    ],
    resume: Annotated[
        Optional[str],
        typer.Option("--resume", help="Resume from run-id."),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Validate config only, do not execute."),
    ] = False,
):
    """Train a model using the specified experiment config."""
    typer.echo(f"[Sprint 1 stub] experiment train {config}")
    if dry_run:
        typer.echo("  Dry run: validating config only.")
    if resume:
        typer.echo(f"  Resuming from run: {resume}")
