"""Per-run artifacts.json index — catalogs all outputs of a single Run."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from traceos.artifacts.layout import (
    FILE_ARTIFACTS_INDEX,
    resolve_checkpoint_path,
    resolve_summary_path,
    resolve_events_path,
)


def write_artifact_index(run_dir: Path, run_id: str, experiment_id: str,
                         spec_name: str, plugin: str,
                         success_rate: float | None = None,
                         num_events: int = 0) -> Path:
    """Write artifacts.json for a completed Run.

    Returns the path to the written index.
    """
    run_dir = Path(run_dir)
    index = {
        "run_id": run_id,
        "experiment_id": experiment_id,
        "experiment_name": spec_name,
        "plugin": plugin,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": {
            "config": str(run_dir / "experiment.json"),
            "events": str(run_dir / "events.jsonl"),
            "checkpoint": str(resolve_checkpoint_path(run_dir))
                if resolve_checkpoint_path(run_dir).exists() else None,
            "summary": str(resolve_summary_path(run_dir))
                if resolve_summary_path(run_dir).exists() else None,
        },
        "metrics": {
            "success_rate": success_rate,
            "num_events": num_events,
        },
    }
    # Remove None values
    index["files"] = {k: v for k, v in index["files"].items() if v is not None}

    dest = run_dir / FILE_ARTIFACTS_INDEX
    dest.write_text(json.dumps(index, indent=2), encoding="utf-8")
    return dest


def read_artifact_index(run_dir: Path) -> dict | None:
    """Read the artifacts.json for a Run. Returns None if not found."""
    path = Path(run_dir) / FILE_ARTIFACTS_INDEX
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
