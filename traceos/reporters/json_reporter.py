"""JSON reporter — generates standardized summary.json from a Run's artifacts."""

from __future__ import annotations

import json
from pathlib import Path


def generate_json_report(run_dir: Path) -> dict:
    """Read artifacts from a completed Run and produce a standardized report dict.

    Args:
        run_dir: Path to outputs/<run-id>/

    Returns:
        dict with summary, events, artifacts, and config sections.
    """
    run_dir = Path(run_dir)

    report = {
        "generated_by": "traceos-json-reporter",
        "run_id": run_dir.name,
    }

    # ── Experiment config ────────────────────────────
    config_path = run_dir / "experiment.json"
    if config_path.exists():
        report["config"] = json.loads(config_path.read_text(encoding="utf-8"))

    # ── Evaluation summary ───────────────────────────
    summary_path = run_dir / "eval" / "summary.json"
    if summary_path.exists():
        report["evaluation"] = json.loads(summary_path.read_text(encoding="utf-8"))

    # ── Events ───────────────────────────────────────
    events_path = run_dir / "events.jsonl"
    if events_path.exists():
        events = []
        with open(events_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        report["events"] = {
            "total": len(events),
            "timeline": events,
        }

    # ── Artifacts index ──────────────────────────────
    artifacts_path = run_dir / "artifacts.json"
    if artifacts_path.exists():
        report["artifacts"] = json.loads(artifacts_path.read_text(encoding="utf-8"))

    # ── Compute derived metrics ──────────────────────
    eval_data = report.get("evaluation", {})
    report["summary"] = {
        "success_rate": eval_data.get("success_rate"),
        "num_episodes": eval_data.get("num_episodes", 0),
        "num_success": eval_data.get("num_success", 0),
        "num_events": report.get("events", {}).get("total", 0),
    }

    return report


def write_json_report(run_dir: Path, output_path: Path | None = None) -> Path:
    """Generate and write the JSON report.

    Returns the path to the written file.
    """
    report = generate_json_report(run_dir)
    dest = output_path or (Path(run_dir) / "report.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return dest
