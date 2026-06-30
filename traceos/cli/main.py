"""`experiment` entry point."""

import typer

from traceos import __version__
from traceos.cli.run import run_cmd
from traceos.cli.train import train_cmd
from traceos.cli.evaluate import evaluate_cmd
from traceos.cli.report import report_cmd
from traceos.cli.analyze import analyze_cmd
from traceos.cli.compare import compare_cmd
from traceos.cli.datasets import datasets_app
from traceos.cli.runs import runs_app
from traceos.cli.plugins import plugins_app
from traceos.cli.config_cmd import config_app

app = typer.Typer(
    name="experiment",
    help="TraceOS — The Operating System for AI Experiments.",
    add_completion=False,
    invoke_without_command=True,
)


@app.callback()
def version_callback(
    ctx: typer.Context,
    version: bool = typer.Option(False, "--version", "-V", help="Show version."),
):
    if version:
        typer.echo(f"experiment v{__version__}")
        raise typer.Exit()
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())
        raise typer.Exit()


# ── Primary commands ──────────────────────────────────────

app.command(name="run")(run_cmd)
app.command(name="train")(train_cmd)
app.command(name="evaluate")(evaluate_cmd)
app.command(name="report")(report_cmd)
app.command(name="analyze")(analyze_cmd)
app.command(name="compare")(compare_cmd)

# ── Sub-command groups ─────────────────────────────────────

app.add_typer(datasets_app, name="datasets", help="Manage datasets.")
app.add_typer(runs_app, name="runs", help="Manage experiment runs.")
app.add_typer(plugins_app, name="plugins", help="Manage plugins.")
app.add_typer(config_app, name="config", help="Manage configuration.")


if __name__ == "__main__":
    app()
