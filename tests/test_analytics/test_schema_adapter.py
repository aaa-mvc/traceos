"""Schema adapter tests — verify transformation-only behavior."""

import tempfile
from pathlib import Path

import pytest

from traceos.analytics.capability.schema_adapter import (
    SchemaValidationError,
    load_schema,
    validate_schema,
)
from traceos.core.domain import CapabilityDimension

VALID_SCHEMA = """
domain: robotics
capabilities:
  - id: cap_success
    label: "Success Rate"
    metrics:
      - id: met_success_rate
        name: "Task Success Rate"
        unit: "%"
  - id: cap_precision
    label: "Precision"
    metrics:
      - id: met_trajectory_smoothness
        name: "Trajectory Smoothness"
        unit: "score"
  - id: cap_speed
    label: "Speed"
    metrics:
      - id: met_episode_duration
        name: "Episode Duration"
        unit: "seconds"
"""

MISSING_CAPABILITIES = """
domain: agent
"""

BAD_CAP_STRUCTURE = """
domain: agent
capabilities:
  - id: cap_x
    label: "X"
"""

# Schema with explicit weights
WEIGHTED_SCHEMA = """
domain: robotics
capabilities:
  - id: cap_a
    label: "A"
    weight: 0.7
    metrics:
      - id: met_a
        name: "Metric A"
        unit: "%"
  - id: cap_b
    label: "B"
    weight: 0.3
    metrics:
      - id: met_b
        name: "Metric B"
        unit: "score"
"""


def _write_schema(content: str, dir_: str) -> Path:
    p = Path(dir_) / "schema.yaml"
    p.write_text(content, encoding="utf-8")
    return p


def test_load_valid_schema():
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(VALID_SCHEMA, tmp)
        dims = load_schema(path)
        assert len(dims) == 3
        assert isinstance(dims, tuple)  # immutable
        assert dims[0].id == "cap_success"
        assert dims[0].label == "Success Rate"
        assert "met_success_rate" in dims[0].metrics


def test_dimensions_are_frozen():
    """Constraint: output must be immutable."""
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(VALID_SCHEMA, tmp)
        dims = load_schema(path)
        with pytest.raises(Exception):
            dims[0].id = "changed"  # type: ignore


def test_reject_missing_capabilities():
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(MISSING_CAPABILITIES, tmp)
        with pytest.raises(SchemaValidationError):
            load_schema(path)


def test_reject_bad_capability_structure():
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(BAD_CAP_STRUCTURE, tmp)
        with pytest.raises(SchemaValidationError):
            load_schema(path)


def test_reject_missing_file():
    with pytest.raises(FileNotFoundError):
        load_schema("/nonexistent/schema.yaml")


def test_validate_returns_errors():
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(MISSING_CAPABILITIES, tmp)
        errors = validate_schema(path)
        assert len(errors) == 1
        assert "Missing" in errors[0]


def test_validate_returns_empty_on_valid():
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(VALID_SCHEMA, tmp)
        assert validate_schema(path) == []


def test_weighted_schema():
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(WEIGHTED_SCHEMA, tmp)
        dims = load_schema(path)
        assert dims[0].weight == 0.7
        assert dims[1].weight == 0.3


def test_no_runtime_participation():
    """Constraint: schema_adapter does not modify any runtime module state."""
    # The module must be importable without side effects
    import traceos.analytics.capability.schema_adapter as sa
    # Calling load_schema must not alter robotics.py's behavior
    import traceos.analytics.capability.robotics as robotics
    original_analyze = robotics.RoboticsCapabilityAnalyzer.analyze
    with tempfile.TemporaryDirectory() as tmp:
        path = _write_schema(VALID_SCHEMA, tmp)
        load_schema(path)
    # Robotics analyzer is untouched
    assert robotics.RoboticsCapabilityAnalyzer.analyze is original_analyze
