"""`experiment evaluate` — evaluation only."""

from pathlib import Path
from typing import Annotated, Optional

import typer


def evaluate_cmd(
    run_id: Annotated[
        str,
        typer.Argument(help="Run ID to evaluate."),
    ],
    task: Annotated[
        Optional[str],
        typer.Option("--task", help="Override eval task name."),
    ] = None,
    num_worlds: Annotated[
        Optional[int],
        typer.Option("--num-worlds", help="Override number of evaluation episodes."),
    ] = None,
    no_video: Annotated[
        bool,
        typer.Option("--no-video", help="Skip video recording."),
    ] = False,
):
    """Evaluate a trained model checkpoint."""
    typer.echo(f"[Sprint 1 stub] experiment evaluate {run_id}")
    if task:
        typer.echo(f"  Task: {task}")
    if num_worlds:
        typer.echo(f"  Num worlds: {num_worlds}")
