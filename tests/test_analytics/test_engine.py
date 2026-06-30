"""AnalysisEngine integration tests."""

import json
import tempfile
from pathlib import Path

from traceos.analytics.engine import AnalysisEngine
from traceos.analytics.capability.robotics import RoboticsCapabilityAnalyzer
from traceos.analytics.failure.robotics import RoboticsFailureAnalyzer
from traceos.analytics.recommendation.base import RecommendationAnalyzer


def _setup_run_dir(base: Path, success_rate=0.85, num_episodes=10) -> Path:
    run_dir = base / "run_test"
    eval_dir = run_dir / "eval"
    eval_dir.mkdir(parents=True)
    (eval_dir / "summary.json").write_text(json.dumps({
        "task_name": "test", "success_rate": success_rate,
        "num_episodes": num_episodes,
        "num_success": int(num_episodes * success_rate),
        "per_episode": [
            {"episode_id": i, "success": i < int(num_episodes * success_rate),
             "duration_s": 15.0 if i < int(num_episodes * success_rate) else 30.0}
            for i in range(num_episodes)
        ],
    }))
    (run_dir / "experiment.json").write_text(json.dumps(
        {"id": "exp_test", "name": "test", "dataset": {"plugin": "mock"}}))
    (run_dir / "events.jsonl").write_text(
        '{"event_type":"experiment.created","timestamp":"2026-01-01T00:00:00Z"}\n'
        '{"event_type":"run.completed","timestamp":"2026-01-01T01:00:00Z"}\n')
    return run_dir


def test_engine_produces_analysis_object():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        engine = AnalysisEngine([
            RoboticsCapabilityAnalyzer(),
            RoboticsFailureAnalyzer(),
            RecommendationAnalyzer(),
        ])
        analysis = engine.analyze(run_dir, run_id="run_test", experiment_id="exp_test")
        assert analysis.analysis_id.startswith("anl_")
        assert len(analysis.capability) == 4  # success, precision, speed, robustness
        assert analysis.failure.total_failures > 0
        assert len(analysis.recommendations) >= 1


def test_engine_handles_missing_eval():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = Path(tmp) / "run_empty"
        run_dir.mkdir()
        engine = AnalysisEngine([RoboticsCapabilityAnalyzer()])
        analysis = engine.analyze(run_dir)
        assert analysis.capability == {}


def test_engine_compare_two_runs():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        r1 = _setup_run_dir(base / "run_1", success_rate=0.80, num_episodes=10)
        r2 = _setup_run_dir(base / "run_2", success_rate=0.90, num_episodes=10)
        engine = AnalysisEngine([
            RoboticsCapabilityAnalyzer(),
            RoboticsFailureAnalyzer(),
        ])
        comparison = engine.compare([r1, r2], ["run_1", "run_2"])
        assert len(comparison.dimensions) == 4
        # Find success rate dimension
        sr_dim = [d for d in comparison.dimensions if d.name == "Success Rate"]
        assert len(sr_dim) == 1
        assert sr_dim[0].delta_pct > 0  # run_2 is better


def test_engine_output_is_json_serializable():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = _setup_run_dir(Path(tmp))
        engine = AnalysisEngine([
            RoboticsCapabilityAnalyzer(),
            RoboticsFailureAnalyzer(),
            RecommendationAnalyzer(),
        ])
        analysis = engine.analyze(run_dir, run_id="run_test")
        from dataclasses import asdict
        serialized = json.dumps(asdict(analysis), default=str)
        assert "capability" in serialized
        assert "failure" in serialized
