"""Adapter SDK helper utilities — validation, logging, path tools."""

from __future__ import annotations

from pathlib import Path


def ensure_dir(path: Path) -> Path:
    """Create directory if it doesn't exist. Return the path."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def is_valid_uuid7_prefix(prefix: str, value: str) -> bool:
    """Check if a value starts with the expected UUID7 prefix.

    Args:
        prefix: Expected prefix, e.g. 'exp_', 'run_', 'ds_'.
        value: The ID string to validate.

    Returns:
        True if value starts with prefix and has reasonable length.
    """
    return value.startswith(prefix) and len(value) >= len(prefix) + 10


def collect_errors(*error_lists: list[str]) -> list[str]:
    """Flatten multiple error lists into one. Filters empty strings.

    Usage:
        errors = collect_errors(
            dataset.validate(spec),
            model.validate(spec),
            trainer.validate(spec),
        )
        if errors:
            raise ConfigError("; ".join(errors))
    """
    result: list[str] = []
    for lst in error_lists:
        result.extend(e for e in lst if e)
    return result
