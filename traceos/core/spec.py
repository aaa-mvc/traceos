"""YAML → ExperimentSpec parser with pydantic validation (RFC-0001)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from traceos.core.domain import (
    AnalysisSpec,
    ArtifactSpec,
    CapabilityDimension,
    DatasetSpec,
    EvalTask,
    EnvironmentSpec,
    EvaluationSpec,
    ExperimentSpec,
    MetadataSpec,
    ModelSpec,
    OptimizerSpec,
    SchedulerSpec,
    TrainerSpec,
)
from traceos.core.errors import ConfigError


def _get(d: dict, *keys: str, default: Any = None) -> Any:
    """Safe nested dict access."""
    for key in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(key, {})
    return d if d != {} else default


def parse_dataset(section: dict) -> DatasetSpec:
    return DatasetSpec(
        id=_get(section, "id", default=""),
        plugin=_get(section, "plugin", default=""),
        name=_get(section, "name", default=""),
        version=_get(section, "version", default="latest"),
        format=_get(section, "format", default="mcap"),
        splits=_get(section, "splits", default=["train", "val"]),
        cache_dir=_get(section, "cache_dir", default="./cache"),
        params=_get(section, "params", default={}),
    )


def parse_model(section: dict) -> ModelSpec:
    return ModelSpec(
        id=_get(section, "id", default=""),
        plugin=_get(section, "plugin", default=""),
        architecture=_get(section, "architecture", default=""),
        checkpoint=_get(section, "checkpoint", default=None),
        config=_get(section, "config", default={}),
    )


def parse_environment(section: dict) -> EnvironmentSpec:
    return EnvironmentSpec(
        id=_get(section, "id", default=""),
        type=_get(section, "type", default="sim"),
        simulator=_get(section, "simulator", default=None),
    )


def parse_trainer(section: dict) -> TrainerSpec:
    opt = _get(section, "optimizer", default={})
    sched = _get(section, "scheduler", default={})
    return TrainerSpec(
        id=_get(section, "id", default=""),
        plugin=_get(section, "plugin", default=""),
        batch_size=_get(section, "batch_size", default=90),
        steps=_get(section, "steps", default=75000),
        learning_rate=_get(section, "learning_rate", default=1e-4),
        gpus=_get(section, "gpus", default=8),
        mixed_precision=_get(section, "mixed_precision", default="bf16"),
        optimizer=OptimizerSpec(
            type=_get(opt, "type", default="adamw"),
            beta1=_get(opt, "beta1", default=0.9),
            beta2=_get(opt, "beta2", default=0.95),
            weight_decay=_get(opt, "weight_decay", default=0.01),
        ),
        scheduler=SchedulerSpec(
            type=_get(sched, "type", default="linear_warmup"),
            warmup_steps=_get(sched, "warmup_steps", default=1000),
        ),
        params=_get(section, "params", default={}),
    )


def parse_evaluation(section: dict) -> EvaluationSpec:
    tasks = []
    for t in _get(section, "tasks", default=[]):
        tasks.append(EvalTask(
            id=_get(t, "id", default=""),
            name=_get(t, "name", default=""),
            type=_get(t, "type", default="sim"),
            num_episodes=_get(t, "num_episodes", default=20),
            timeout_per_episode=_get(t, "timeout_per_episode", default=120),
            params=_get(t, "params", default={}),
        ))
    return EvaluationSpec(
        id=_get(section, "id", default=""),
        plugin=_get(section, "plugin", default=""),
        tasks=tasks,
        save_video=_get(section, "save_video", default=True),
        seed=_get(section, "seed", default=20260511),
        metrics=_get(section, "metrics", default=[]),
    )


def parse_analysis(section: dict) -> AnalysisSpec:
    dims = []
    for d in _get(section, "dimensions", default=[]):
        dims.append(CapabilityDimension(
            id=_get(d, "id", default=""),
            name=_get(d, "name", default=""),
            label=_get(d, "label", default=""),
            weight=_get(d, "weight", default=0.0),
            metrics=_get(d, "metrics", default=[]),
        ))
    return AnalysisSpec(
        id=_get(section, "id", default=""),
        capability_schema=_get(section, "capability_schema", default="robotics"),
        dimensions=dims,
        failure_taxonomy=_get(section, "failure_taxonomy", default=None),
        radar=_get(section, "radar", default=True),
    )


def parse_artifacts(section: dict) -> ArtifactSpec:
    return ArtifactSpec(
        checkpoint=_get(section, "checkpoint", default=True),
        videos=_get(section, "videos", default=True),
        metrics=_get(section, "metrics", default=True),
        logs=_get(section, "logs", default=True),
        summary=_get(section, "summary", default=True),
        report=_get(section, "report", default=True),
        analysis=_get(section, "analysis", default=True),
    )


def parse_metadata(section: dict) -> MetadataSpec:
    return MetadataSpec(
        id=_get(section, "id", default=""),
        tags=_get(section, "tags", default=[]),
        authors=_get(section, "authors", default=[]),
        project=_get(section, "project", default=""),
    )


def load_experiment_spec(path: str | Path) -> ExperimentSpec:
    """Parse a YAML config file into an ExperimentSpec.

    Args:
        path: Path to experiment YAML file.

    Returns:
        ExperimentSpec dataclass.

    Raises:
        ConfigError: If the file is missing or malformed.
    """
    path = Path(path).expanduser().resolve()
    if not path.exists():
        raise ConfigError(f"Config file not found: {path}")

    with open(path, encoding="utf-8") as f:
        content = f.read()
    raw = yaml.safe_load(content)

    if not isinstance(raw, dict) or "experiment" not in raw:
        raise ConfigError(f"Invalid config: missing top-level 'experiment' key in {path}")

    exp = raw["experiment"]

    return ExperimentSpec(
        id=_get(exp, "id", default=""),
        name=_get(exp, "name", default=""),
        description=_get(exp, "description", default=""),
        version=_get(exp, "version", default="1.0.0"),
        dataset=parse_dataset(_get(exp, "dataset", default={})),
        model=parse_model(_get(exp, "model", default={})),
        environment=parse_environment(_get(exp, "environment", default={})),
        trainer=parse_trainer(_get(exp, "trainer", default={})),
        evaluation=parse_evaluation(_get(exp, "evaluation", default={})),
        analysis=parse_analysis(_get(exp, "analysis", default={})),
        artifacts=parse_artifacts(_get(exp, "artifacts", default={})),
        metadata=parse_metadata(_get(exp, "metadata", default={})),
    )
