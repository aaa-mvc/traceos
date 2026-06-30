"""Plugin auto-discovery via entry_points."""

from __future__ import annotations

from importlib.metadata import entry_points
from typing import Any


def list_installed_plugins() -> list[str]:
    """Return list of installed plugin names from entry_points group 'traceos.plugins'."""
    try:
        eps = entry_points(group="traceos.plugins")
        return [ep.name for ep in eps]
    except Exception:
        return []


def load_plugin(name: str) -> Any | None:
    """Load a plugin module by name.

    Args:
        name: Plugin name as registered in entry_points.

    Returns:
        The plugin module object, or None if not found.
    """
    try:
        eps = entry_points(group="traceos.plugins")
        for ep in eps:
            if ep.name == name:
                return ep.load()
    except Exception:
        pass
    return None
