"""`experiment plugins` — plugin management."""

from typing import Annotated

import typer

plugins_app = typer.Typer(help="Manage plugins.", no_args_is_help=True)


@plugins_app.command(name="list")
def plugins_list():
    """List installed plugins."""
    typer.echo("[Sprint 1 stub] experiment plugins list")
    typer.echo("  No plugins installed yet (stub).")
    typer.echo("  Available slots: abc, mock, lerobot, openvla, act, pi0")


@plugins_app.command(name="info")
def plugins_info(
    name: Annotated[
        str,
        typer.Argument(help="Plugin name."),
    ],
):
    """Show plugin details."""
    typer.echo(f"[Sprint 1 stub] experiment plugins info {name}")


@plugins_app.command(name="validate")
def plugins_validate(
    name: Annotated[
        str,
        typer.Argument(help="Plugin name to validate."),
    ],
):
    """Validate a plugin's adapters."""
    typer.echo(f"[Sprint 1 stub] experiment plugins validate {name}")
