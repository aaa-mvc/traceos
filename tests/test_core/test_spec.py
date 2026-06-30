"""YAML config parsing tests."""

import tempfile
from pathlib import Path

import pytest

from traceos.core.errors import ConfigError
from traceos.core.spec import load_experiment_spec


def test_load_valid_mock_config():
    """Parse mock_bottles.yaml successfully."""
    config_path = Path(__file__).resolve().parents[2] / "configs" / "mock_bottles.yaml"
    if not config_path.exists():
        pytest.skip("mock_bottles.yaml not found")
    spec = load_experiment_spec(config_path)
    assert spec.name == "mock-bottles-v1"
    assert spec.dataset.plugin == "mock"
    assert spec.trainer.plugin == "mock"
    assert spec.evaluation.plugin == "mock"


def test_load_valid_bottle_config():
    """Parse bottle.yaml successfully."""
    config_path = Path(__file__).resolve().parents[2] / "configs" / "bottle.yaml"
    if not config_path.exists():
        pytest.skip("bottle.yaml not found")
    spec = load_experiment_spec(config_path)
    assert spec.name == "bottle-golden-demo"
    assert spec.dataset.plugin == "abc"
    assert spec.trainer.plugin == "abc"


def test_parse_dataset_values():
    config_path = Path(__file__).resolve().parents[2] / "configs" / "mock_bottles.yaml"
    if not config_path.exists():
        pytest.skip("mock_bottles.yaml not found")
    spec = load_experiment_spec(config_path)
    ds = spec.dataset
    assert ds.params.get("num_episodes") == 5


def test_parse_trainer_values():
    config_path = Path(__file__).resolve().parents[2] / "configs" / "bottle.yaml"
    if not config_path.exists():
        pytest.skip("bottle.yaml not found")
    spec = load_experiment_spec(config_path)
    t = spec.trainer
    assert t.batch_size == 90
    assert t.steps == 75000
    assert t.learning_rate == 1e-4
    assert t.gpus == 8


def test_parse_eval_values():
    config_path = Path(__file__).resolve().parents[2] / "configs" / "bottle.yaml"
    if not config_path.exists():
        pytest.skip("bottle.yaml not found")
    spec = load_experiment_spec(config_path)
    e = spec.evaluation
    assert len(e.tasks) == 1
    assert e.tasks[0].num_episodes == 20
    assert "success_rate" in e.metrics


def test_missing_config():
    with pytest.raises(ConfigError):
        load_experiment_spec("/nonexistent/path.yaml")


def test_parse_analysis_dimensions():
    config_path = Path(__file__).resolve().parents[2] / "configs" / "bottle.yaml"
    if not config_path.exists():
        pytest.skip("bottle.yaml not found")
    spec = load_experiment_spec(config_path)
    dims = spec.analysis.dimensions
    assert len(dims) == 4
    weight_sum = sum(d.weight for d in dims)
    assert abs(weight_sum - 1.0) < 1e-6
