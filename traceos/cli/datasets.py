"""`experiment datasets` — dataset management."""

from typing import Annotated, Optional

import typer

datasets_app = typer.Typer(help="Manage datasets.", no_args_is_help=True)


@datasets_app.command(name="list")
def datasets_list(
    plugin: Annotated[
        Optional[str],
        typer.Option("--plugin", help="Filter by plugin name."),
    ] = None,
):
    """List available datasets."""
    typer.echo("[Sprint 1 stub] experiment datasets list")
    if plugin:
        typer.echo(f"  Plugin filter: {plugin}")
    else:
        typer.echo("  No datasets installed yet (stub).")


@datasets_app.command(name="download")
def datasets_download(
    name: Annotated[
        str,
        typer.Argument(help="Dataset name to download."),
    ],
    plugin: Annotated[
        Optional[str],
        typer.Option("--plugin", help="Plugin to use for download."),
    ] = None,
    split: Annotated[
        str,
        typer.Option("--split", help="train | val | all."),
    ] = "train",
):
    """Download a dataset."""
    typer.echo(f"[Sprint 1 stub] experiment datasets download {name}")
    typer.echo(f"  Split: {split}")


@datasets_app.command(name="info")
def datasets_info(
    name: Annotated[
        str,
        typer.Argument(help="Dataset name."),
    ],
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Machine-readable output."),
    ] = False,
):
    """Show dataset details."""
    typer.echo(f"[Sprint 1 stub] experiment datasets info {name}")
    if json_output:
        typer.echo('  {"status": "stub", "name": "' + name + '"}')
