"""Test each CLI command --help returns 0."""

import pytest
from typer.testing import CliRunner

from traceos.cli.main import app

runner = CliRunner()

# (command, expected_substring)
COMMANDS = [
    (["run", "--help"], "Run a complete experiment"),
    (["train", "--help"], "Train a model"),
    (["evaluate", "--help"], "Evaluate a trained model"),
    (["report", "--help"], "Generate a report"),
    (["analyze", "--help"], "Analyze a run"),
    (["compare", "--help"], "Compare two experiment runs"),
    (["datasets", "--help"], "Manage datasets"),
    (["datasets", "list", "--help"], "List available datasets"),
    (["datasets", "download", "--help"], "Download a dataset"),
    (["datasets", "info", "--help"], "Show dataset details"),
    (["runs", "--help"], "Manage experiment runs"),
    (["runs", "list", "--help"], "List experiment runs"),
    (["runs", "info", "--help"], "Show run details"),
    (["runs", "delete", "--help"], "Delete a run"),
    (["runs", "clean", "--help"], "Clean old runs"),
    (["plugins", "--help"], "Manage plugins"),
    (["plugins", "list", "--help"], "List installed plugins"),
    (["plugins", "info", "--help"], "Show plugin details"),
    (["plugins", "validate", "--help"], "Validate a plugin"),
    (["config", "--help"], "Manage configuration"),
    (["config", "show", "--help"], "Show current configuration"),
    (["config", "init", "--help"], "Initialize a TraceOS"),
    (["config", "validate", "--help"], "Validate a config"),
]


@pytest.mark.parametrize("args,expected", COMMANDS)
def test_command_help(args, expected):
    """Each command --help returns 0 and shows expected text."""
    result = runner.invoke(app, args)
    assert result.exit_code == 0, f"Failed: {' '.join(args)}"
    assert expected in result.stdout, f"Missing '{expected}' in: {' '.join(args)}"
