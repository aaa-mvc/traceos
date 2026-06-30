"""`experiment runs` — run management with RunRegistry."""

import json
from pathlib import Path
from typing import Annotated, Optional

import typer

from traceos.core.registry import RunRegistry

runs_app = typer.Typer(help="Manage experiment runs.", no_args_is_help=True)


def _get_registry() -> RunRegistry:
    return RunRegistry("outputs")


@runs_app.command(name="list")
def runs_list(
    limit: Annotated[int, typer.Option("--limit", help="Max runs to show.")] = 50,
    status: Annotated[Optional[str], typer.Option("--status", help="Filter by status.")] = None,
    plugin: Annotated[Optional[str], typer.Option("--plugin", help="Filter by plugin.")] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Machine-readable output.")] = False,
):
    """List experiment runs."""
    reg = _get_registry()
    runs = reg.list(limit=limit, status=status, plugin=plugin)
    if json_output:
        typer.echo(json.dumps({"runs": runs, "count": len(runs)}, indent=2))
    elif not runs:
        typer.echo("No runs found.")
    else:
        typer.echo(f"{'RUN ID':<16} {'NAME':<24} {'PLUGIN':<8} {'SUCCESS':<8} {'EVENTS':<8}")
        typer.echo("-" * 66)
        for r in runs:
            sr = f"{r.get('success_rate', 0):.1%}" if r.get("success_rate") is not None else "-"
            typer.echo(f"{r['run_id']:<16} {r['name']:<24} {r['plugin']:<8} {sr:<8} {r.get('num_events', 0):<8}")
        typer.echo(f"\n{len(runs)} run(s).")


@runs_app.command(name="info")
def runs_info(
    run_id: Annotated[str, typer.Argument(help="Run ID.")],
    json_output: Annotated[bool, typer.Option("--json", help="Machine-readable output.")] = False,
):
    """Show run details including artifact index."""
    reg = _get_registry()
    entry = reg.get(run_id)
    if not entry:
        typer.echo(f"Run not found: {run_id}", err=True)
        raise typer.Exit(code=10)

    # Also read per-run artifacts.json
    from traceos.artifacts.index import read_artifact_index
    run_dir = Path("outputs") / run_id
    art_index = read_artifact_index(run_dir)

    if json_output:
        output = {"registry": entry, "artifacts": art_index}
        typer.echo(json.dumps(output, indent=2, default=str))
    else:
        typer.echo(f"Run: {run_id}")
        typer.echo(f"  Experiment: {entry.get('name')}")
        typer.echo(f"  Plugin:     {entry.get('plugin')}")
        typer.echo(f"  Status:     {entry.get('status')}")
        typer.echo(f"  Created:    {entry.get('created_at')}")
        if entry.get("success_rate") is not None:
            typer.echo(f"  Success:    {entry['success_rate']:.1%}")
        typer.echo(f"  Events:     {entry.get('num_events', 0)}")
        if art_index:
            typer.echo(f"  Artifacts:")
            for name, path in art_index.get("files", {}).items():
                typer.echo(f"    {name}: {path}")


@runs_app.command(name="delete")
def runs_delete(
    run_id: Annotated[str, typer.Argument(help="Run ID to delete.")],
    force: Annotated[bool, typer.Option("--force", help="Skip confirmation.")] = False,
):
    """Delete a run and its artifacts."""
    reg = _get_registry()
    if not force:
        entry = reg.get(run_id)
        if not entry:
            typer.echo(f"Run not found: {run_id}", err=True)
            raise typer.Exit(code=10)
        typer.echo(f"WARNING: This will delete all artifacts for run {run_id} ({entry.get('name')}).")
        typer.echo("Use --force to confirm.")
        return

    # Remove registry entry
    deleted = reg.delete(run_id)
    if not deleted:
        typer.echo(f"Run not found: {run_id}", err=True)
        raise typer.Exit(code=10)
    typer.echo(f"Deleted registry entry: {run_id}")

    # Remove run directory
    import shutil
    run_dir = Path("outputs") / run_id
    if run_dir.exists():
        shutil.rmtree(run_dir)
        typer.echo(f"Deleted artifacts: {run_dir}")


@runs_app.command(name="clean")
def runs_clean(
    before: Annotated[Optional[str], typer.Option("--before", help="Delete runs before date (YYYY-MM-DD).")] = None,
    dry_run: Annotated[bool, typer.Option("--dry-run", help="List only, do not delete.")] = False,
):
    """Clean old runs before a date."""
    reg = _get_registry()
    removed = reg.clean(before_date=before, dry_run=dry_run)
    if not removed:
        typer.echo("No runs to clean.")
    elif dry_run:
        typer.echo(f"Would delete {len(removed)} run(s):")
        for rid in removed:
            typer.echo(f"  {rid}")
    else:
        typer.echo(f"Deleted {len(removed)} run(s).")
        # Also remove directories
        import shutil
        for rid in removed:
            run_dir = Path("outputs") / rid
            if run_dir.exists():
                shutil.rmtree(run_dir)
