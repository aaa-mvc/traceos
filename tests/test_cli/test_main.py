"""Test CLI entry point and global options."""

from typer.testing import CliRunner

from traceos.cli.main import app

runner = CliRunner()


def test_version():
    """experiment --version returns 0."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "experiment v" in result.stdout


def test_help():
    """experiment --help returns 0 and lists commands."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "run" in result.stdout
    assert "train" in result.stdout
    assert "evaluate" in result.stdout
    assert "report" in result.stdout
    assert "analyze" in result.stdout
    assert "compare" in result.stdout
    assert "datasets" in result.stdout
    assert "runs" in result.stdout
    assert "plugins" in result.stdout
    assert "config" in result.stdout
