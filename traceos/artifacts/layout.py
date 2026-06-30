"""Standard artifact directory layout (RFC-0004).

Every Run produces the same directory structure under outputs/<run-id>/.
"""

from __future__ import annotations

from pathlib import Path

# ── Standard directory names ──────────────────────────────

DIR_CHECKPOINT = "checkpoint"
DIR_VIDEOS = "videos"
DIR_TRAIN = "train"
DIR_EVAL = "eval"

# ── Standard file names ───────────────────────────────────

FILE_CONFIG = "config.yaml"
FILE_EXPERIMENT_JSON = "experiment.json"
FILE_STDOUT = "stdout.log"
FILE_STDERR = "stderr.log"
FILE_METRICS = "metrics.jsonl"
FILE_SUMMARY = "summary.json"
FILE_ANALYSIS = "analysis.json"
FILE_REPORT = "report.html"
FILE_EVENTS = "events.jsonl"
FILE_ARTIFACTS_INDEX = "artifacts.json"


def create_run_layout(run_dir: Path) -> dict[str, Path]:
    """Create the standard artifact directory structure.

    Returns a dict of directory paths for programmatic use.
    """
    run_dir = Path(run_dir)
    dirs = {
        "root": run_dir,
        "checkpoint": run_dir / DIR_CHECKPOINT,
        "videos": run_dir / DIR_VIDEOS,
        "train": run_dir / DIR_TRAIN,
        "eval": run_dir / DIR_EVAL,
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return dirs


def resolve_checkpoint_path(run_dir: Path) -> Path:
    """Find the checkpoint file in the standard location."""
    ckpt = run_dir / DIR_TRAIN / DIR_CHECKPOINT / "last.pt"
    if ckpt.exists():
        return ckpt
    # Fallback: direct checkpoint dir
    ckpt2 = run_dir / DIR_CHECKPOINT / "last.pt"
    if ckpt2.exists():
        return ckpt2
    return ckpt  # Return expected path even if not found


def resolve_summary_path(run_dir: Path) -> Path:
    """Find the summary.json in the standard location."""
    return run_dir / DIR_EVAL / FILE_SUMMARY


def resolve_events_path(run_dir: Path) -> Path:
    """Find the events.jsonl in the standard location."""
    return run_dir / FILE_EVENTS


def snapshot_config(spec, run_dir: Path) -> Path:
    """Save a frozen copy of the experiment config to the run directory.

    Returns the path to the saved config.
    """
    import json
    from dataclasses import asdict

    dest = run_dir / FILE_EXPERIMENT_JSON
    dest.write_text(json.dumps(asdict(spec), indent=2, default=str), encoding="utf-8")
    return dest
