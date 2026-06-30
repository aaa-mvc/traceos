"""HTML reporter tests."""

import json
import tempfile
from pathlib import Path

from traceos.reporters.html_reporter import generate_html_report, write_html_report


def _setup_run_dir(base: Path) -> Path:
    run_dir = base / "run_test"
    eval_dir = run_dir / "eval"
    eval_dir.mkdir(parents=True)
    (eval_dir / "summary.json").write_text(
        json.dumps({"task_name": "test", "success_rate": 0.85,
                    "num_episodes": 10, "num_success": 8,
                    "per_episode": [
                        {"episode_id": 0, "success": True, "duration_s": 15.0},
                        {"episode_id": 1, "success": False, "duration_s": 22.0},
                    ]}))
    (run_dir / "experiment.json").write_text(
        json.dumps({"id": "exp_test", "name": "test-report",
                    "dataset": {"plugin": "mock"}}))
    (run_dir / "events.jsonl").write_text(
        '{"event_type":"experiment.created","timestamp":"2026-01-01T00:00:00+00:00"}\n'
        '{"event_type":"run.completed","timestamp":"2026-01-01T01:00:00+00:00"}\n')
    return run_dir


def test_html_report_contains_required_sections():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        html = generate_html_report(run_dir)
        assert "<title>Trace Report:" in html
        assert "test-report" in html
        assert "85.0%" in html
        assert "Success Rate" in html
        assert "Event Timeline" in html
        assert "Episode Details" in html
        assert "Config Snapshot" in html


def test_html_report_is_self_contained():
    """No external CSS/JS links — Sprint 4 constraint."""
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        html = generate_html_report(run_dir)
        assert 'href="http' not in html, "External CSS link found"
        assert 'src="http' not in html, "External JS link found"
        assert '<link rel="stylesheet"' not in html, "External stylesheet found"


def test_html_report_shows_episode_results():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        html = generate_html_report(run_dir)
        assert "SUCCESS" in html
        assert "FAILED" in html


def test_write_html_report_creates_file():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        dest = write_html_report(run_dir)
        assert dest.exists()
        assert dest.suffix == ".html"


def test_html_report_no_react():
    """Confirm no React/Next.js/Vue/Angular dependency."""
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        html = generate_html_report(run_dir)
        for forbidden in ["react", "next.js", "vue", "angular", "webpack", "node_modules"]:
            assert forbidden not in html.lower(), f"Found '{forbidden}' in HTML"
