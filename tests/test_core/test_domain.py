"""Test domain model construction and serialization."""

import json
from dataclasses import asdict

from traceos.core.domain import (
    ExperimentSpec,
    DatasetSpec,
    ModelSpec,
    EnvironmentSpec,
    TrainerSpec,
    EvaluationSpec,
    EvalTask,
    AnalysisSpec,
    CapabilityDimension,
    ArtifactSpec,
    MetadataSpec,
    RunStatus,
    EventType,
)


def test_dataset_spec_defaults():
    ds = DatasetSpec(id="ds_test", plugin="abc", name="bottles")
    assert ds.format == "mcap"
    assert ds.splits == ["train", "val"]
    assert ds.cache_dir == "./cache"
    assert ds.params == {}


def test_model_spec_defaults():
    m = ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl")
    assert m.checkpoint is None


def test_trainer_spec_defaults():
    t = TrainerSpec(id="trn_test", plugin="abc")
    assert t.batch_size == 90
    assert t.steps == 75000
    assert t.learning_rate == 1e-4


def test_evaluation_spec_with_task():
    task = EvalTask(id="tsk_test", name="put_bottles", num_episodes=10)
    e = EvaluationSpec(id="evl_test", plugin="abc", tasks=[task], metrics=["success_rate"])
    assert len(e.tasks) == 1
    assert e.tasks[0].num_episodes == 10


def test_analysis_spec_dimensions_sum():
    dims = [
        CapabilityDimension(id="c1", name="a", label="A", weight=0.5, metrics=["m1"]),
        CapabilityDimension(id="c2", name="b", label="B", weight=0.5, metrics=["m2"]),
    ]
    a = AnalysisSpec(id="anl_test", dimensions=dims)
    assert abs(sum(d.weight for d in a.dimensions) - 1.0) < 1e-6


def test_full_experiment_spec():
    exp = ExperimentSpec(
        id="exp_test",
        name="test-experiment",
        dataset=DatasetSpec(id="ds_test", plugin="abc", name="bottles"),
        model=ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl"),
        environment=EnvironmentSpec(id="env_test", type="sim"),
        trainer=TrainerSpec(id="trn_test", plugin="abc"),
        evaluation=EvaluationSpec(
            id="evl_test", plugin="abc",
            tasks=[EvalTask(id="tsk_test", name="test_task", num_episodes=5, timeout_per_episode=60)],
            metrics=["success_rate"],
        ),
        analysis=AnalysisSpec(id="anl_test"),
        artifacts=ArtifactSpec(),
        metadata=MetadataSpec(id="met_test"),
    )
    d = asdict(exp)
    assert d["id"] == "exp_test"
    assert d["dataset"]["plugin"] == "abc"


def test_run_status_enum():
    assert RunStatus.PENDING.value == "pending"
    assert RunStatus.COMPLETED.value == "completed"
    assert RunStatus.FAILED.value == "failed"


def test_event_type_enum():
    assert EventType.EXPERIMENT_CREATED.value == "experiment.created"
    assert EventType.TRAINING_STARTED.value == "training.started"
    assert EventType.RUN_COMPLETED.value == "run.completed"


def test_domain_json_serializable():
    """All domain objects should be JSON-serializable via dataclasses.asdict."""
    spec = ExperimentSpec(
        id="exp_json_test",
        name="json-test",
        dataset=DatasetSpec(id="ds_test", plugin="abc", name="bottles"),
        model=ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl"),
        environment=EnvironmentSpec(id="env_test"),
        trainer=TrainerSpec(id="trn_test", plugin="abc"),
        evaluation=EvaluationSpec(
            id="evl_test", plugin="abc",
            tasks=[EvalTask(id="tsk_test", name="test_task", num_episodes=1, timeout_per_episode=60)],
            metrics=["success_rate"],
        ),
        analysis=AnalysisSpec(id="anl_test"),
        artifacts=ArtifactSpec(),
        metadata=MetadataSpec(id="met_test"),
    )
    serialized = json.dumps(asdict(spec))
    assert "exp_json_test" in serialized
    assert "abc" in serialized
