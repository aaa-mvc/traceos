"""Mock Adapter end-to-end tests — SSGS I4 verification."""

import json
import tempfile
from pathlib import Path

from traceos.core.domain import (
    DatasetSpec,
    EvalTask,
    EvaluationSpec,
    ExperimentSpec,
    ModelSpec,
    TrainerSpec,
)
from traceos.plugins.mock.dataset import MockDataset
from traceos.plugins.mock.trainer import MockTrainer
from traceos.plugins.mock.evaluator import MockEvaluator


def test_mock_dataset_creates_episodes():
    ds = MockDataset()
    with tempfile.TemporaryDirectory() as tmp:
        cache = ds.download(DatasetSpec(
            id="ds_test", plugin="mock", name="fake",
            cache_dir=tmp, params={"num_episodes": 3},
        ))
        assert Path(cache).exists()
        episodes = list(Path(cache).rglob("episode_*"))
        assert len(episodes) >= 3


def test_mock_dataset_is_deterministic():
    """Same input → same output (SSGS I4)."""
    ds1 = MockDataset()
    ds2 = MockDataset()
    with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
        spec1 = DatasetSpec(id="ds_test", plugin="mock", name="fake", cache_dir=t1, params={"num_episodes": 5})
        spec2 = DatasetSpec(id="ds_test", plugin="mock", name="fake", cache_dir=t2, params={"num_episodes": 5})
        c1 = ds1.download(spec1)
        c2 = ds2.download(spec2)
        assert len(list(Path(c1).rglob("episode_*"))) == len(list(Path(c2).rglob("episode_*")))


def test_mock_trainer_creates_artifacts():
    trainer = MockTrainer()
    with tempfile.TemporaryDirectory() as tmp:
        spec = ExperimentSpec(
            id="exp_test", name="test",
            trainer=TrainerSpec(id="trn_test", plugin="mock", params={"fake_duration_seconds": 0}),
            dataset=DatasetSpec(id="ds_test", plugin="mock", name="fake"),
            model=ModelSpec(id="mdl_test", plugin="mock", architecture="fake_dit"),
        )
        exit_code = trainer.train(spec, None, Path(tmp))
        assert exit_code == 0
        assert (Path(tmp) / "checkpoint" / "last.pt").exists()
        assert (Path(tmp) / "metrics.jsonl").exists()
        assert (Path(tmp) / "stdout.log").exists()


def test_mock_evaluator_returns_expected_result():
    evaluator = MockEvaluator()
    with tempfile.TemporaryDirectory() as tmp:
        spec = EvaluationSpec(
            id="evl_test", plugin="mock",
            tasks=[EvalTask(id="tsk_test", name="mock_task", num_episodes=5,
                            timeout_per_episode=10, params={"fake_success_rate": 0.8})],
            metrics=["success_rate"],
        )
        result = evaluator.evaluate(None, spec, Path(tmp))
        assert result["success_rate"] == 0.8
        assert result["num_episodes"] == 5
        assert result["num_success"] == 4  # 5 * 0.8 = 4
        assert len(result["per_episode"]) == 5


def test_mock_evaluator_writes_summary_json():
    evaluator = MockEvaluator()
    with tempfile.TemporaryDirectory() as tmp:
        spec = EvaluationSpec(
            id="evl_test", plugin="mock",
            tasks=[EvalTask(id="tsk_test", name="mock_task", num_episodes=3,
                            timeout_per_episode=10, params={"fake_success_rate": 1.0})],
            metrics=["success_rate"],
        )
        evaluator.evaluate(None, spec, Path(tmp))
        summary_path = Path(tmp) / "summary.json"
        assert summary_path.exists()
        data = json.loads(summary_path.read_text())
        assert data["success_rate"] == 1.0


def test_mock_line_count():
    """Mock adapter ≤ 150 lines (SSGS I4 constraint)."""
    import traceos.plugins.mock.dataset as ds
    import traceos.plugins.mock.trainer as tr
    import traceos.plugins.mock.evaluator as ev

    ds_lines = ds.__file__ and len(Path(ds.__file__).read_text(encoding="utf-8").splitlines()) or 0
    tr_lines = tr.__file__ and len(Path(tr.__file__).read_text(encoding="utf-8").splitlines()) or 0
    ev_lines = ev.__file__ and len(Path(ev.__file__).read_text(encoding="utf-8").splitlines()) or 0
    total = ds_lines + tr_lines + ev_lines

    assert total <= 150, f"Mock adapter total lines: {total} (limit: 150)"
