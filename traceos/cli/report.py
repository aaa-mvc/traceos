"""`experiment report` — report generation."""

from pathlib import Path
from typing import Annotated, Optional

import typer


def report_cmd(
    run_id: Annotated[str, typer.Argument(help="Run ID to generate report for.")],
    format: Annotated[str, typer.Option("--format", help="Output format: html | json.")] = "html",
    output: Annotated[Optional[Path], typer.Option("--output", help="Custom output path.")] = None,
):
    """Generate a report from an experiment run."""
    run_dir = Path("outputs") / run_id
    if not run_dir.exists():
        typer.echo(f"Run not found: {run_id}", err=True)
        raise typer.Exit(code=10)

    if format == "json":
        from traceos.reporters.json_reporter import write_json_report
        dest = write_json_report(run_dir, output)
        typer.echo(f"JSON report: {dest}")
    elif format == "html":
        from traceos.reporters.html_reporter import write_html_report
        dest = write_html_report(run_dir, output)
        typer.echo(f"HTML report: {dest}")
    else:
        typer.echo(f"Unknown format: {format}. Use 'html' or 'json'.", err=True)
        raise typer.Exit(code=3)
