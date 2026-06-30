"""JSON reporter tests."""

import json
import tempfile
from pathlib import Path

from traceos.reporters.json_reporter import generate_json_report, write_json_report


def _setup_run_dir(base: Path) -> Path:
    """Create a minimal run directory structure."""
    run_dir = base / "run_test"
    eval_dir = run_dir / "eval"
    eval_dir.mkdir(parents=True)
    (eval_dir / "summary.json").write_text(
        json.dumps({"success_rate": 0.85, "num_episodes": 20, "num_success": 17}))
    (run_dir / "experiment.json").write_text(
        json.dumps({"id": "exp_test", "name": "test-exp",
                    "dataset": {"plugin": "mock"}}))
    (run_dir / "events.jsonl").write_text(
        '{"event_type":"experiment.created","timestamp":"2026-01-01T00:00:00Z"}\n')
    return run_dir


def test_generate_json_report_has_all_sections():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        report = generate_json_report(run_dir)
        assert "summary" in report
        assert "evaluation" in report
        assert "events" in report
        assert "config" in report


def test_json_report_success_rate():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        report = generate_json_report(run_dir)
        assert report["summary"]["success_rate"] == 0.85
        assert report["summary"]["num_episodes"] == 20


def test_write_json_report_creates_file():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        dest = write_json_report(run_dir)
        assert dest.exists()
        assert dest.suffix == ".json"


def test_json_report_handles_missing_data():
    """Gracefully handle runs with no eval data."""
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = Path(tmp) / "run_empty"
        run_dir.mkdir()
        report = generate_json_report(run_dir)
        assert report["summary"]["success_rate"] is None
        assert report["summary"]["num_episodes"] == 0
