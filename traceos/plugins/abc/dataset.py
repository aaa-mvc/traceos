"""ABCDataset — wraps ABC prepare.py for data download."""

from __future__ import annotations

import subprocess
from pathlib import Path

from traceos.adapter_sdk.base import DatasetAdapter
from traceos.plugins.abc.param_map import build_prepare_command


class ABCDataset(DatasetAdapter):
    """ABC dataset adapter — wraps prepare.py via subprocess."""

    @property
    def adapter_id(self) -> str:
        return "abc"

    def download(self, spec) -> Path:
        """Download ABC dataset via uv run prepare.py.

        Args:
            spec: DatasetSpec from parsed YAML.

        Returns:
            Path to cache directory containing prepared data.
        """
        cache_dir = Path(getattr(spec, "cache_dir", "./cache")).expanduser().resolve()
        cache_dir.mkdir(parents=True, exist_ok=True)

        full = getattr(spec, "params", {}).get("full", True)
        checkpoint = getattr(spec, "params", {}).get("checkpoint", False)

        cmd = build_prepare_command(full=full, checkpoint=checkpoint)
        cmd.extend(["--cache", str(cache_dir)])

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600,  # 1 hour for large downloads
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"ABC prepare.py failed (exit {result.returncode}):\n{result.stderr}"
            )

        return cache_dir

    def info(self, spec) -> dict:
        """Return dataset metadata."""
        name = getattr(spec, "name", "unknown")
        return {
            "name": name,
            "plugin": "abc",
            "format": "mcap",
            "download_cmd": "uv run prepare.py --full",
            "preview_cmd": "uv run prepare.py",
        }

    def validate(self, spec) -> list[str]:
        """Validate ABC dataset spec."""
        errors = []
        name = getattr(spec, "name", "")
        if not name:
            errors.append("dataset.name is required")
        return errors
