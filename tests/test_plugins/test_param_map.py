"""ParamMap determinism tests — SSGS I2 verification."""

from traceos.core.domain import (
    DatasetSpec,
    ExperimentSpec,
    ModelSpec,
    TrainerSpec,
)
from traceos.plugins.abc.param_map import (
    ABC_TRAIN_MAP,
    _resolve_path,
    build_train_command,
)


def test_param_map_is_explicit():
    """Every entry in ABC_TRAIN_MAP is explicitly declared."""
    assert len(ABC_TRAIN_MAP) > 0
    for path, flag in ABC_TRAIN_MAP.items():
        assert isinstance(path, str)
        assert flag is None or isinstance(flag, str), f"{path} → {flag}"


def test_resolve_path_trainer():
    spec = ExperimentSpec(
        id="exp_test", name="test",
        dataset=DatasetSpec(id="ds_test", plugin="abc", name="bottles"),
        model=ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl",
                        config={"hidden_size": 1536, "depth": 32, "num_heads": 24}),
        trainer=TrainerSpec(id="trn_test", plugin="abc", batch_size=90, steps=75000,
                            learning_rate=1e-4, gpus=4),
    )
    assert _resolve_path(spec, "trainer.batch_size") == 90
    assert _resolve_path(spec, "trainer.steps") == 75000
    assert _resolve_path(spec, "trainer.learning_rate") == 1e-4
    assert _resolve_path(spec, "model.config.hidden_size") == 1536
    assert _resolve_path(spec, "trainer.gpus") == 4


def test_build_train_command_deterministic():
    """Same spec → same command (SSGS I2)."""
    spec = ExperimentSpec(
        id="exp_test", name="test",
        dataset=DatasetSpec(id="ds_test", plugin="abc", name="bottles"),
        model=ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl",
                        config={"hidden_size": 1536, "depth": 32, "num_heads": 24,
                                "chunk_length": 30, "state_dim": 14, "action_dim": 14}),
        trainer=TrainerSpec(id="trn_test", plugin="abc", batch_size=90, steps=75000,
                            learning_rate=1e-4, gpus=4),
    )
    cmd1 = build_train_command(spec, "/fake/abc")
    cmd2 = build_train_command(spec, "/fake/abc")
    assert cmd1 == cmd2


def test_build_train_command_structure():
    """Verify command structure: uv run torchrun ... train.py [flags]."""
    spec = ExperimentSpec(
        id="exp_test", name="test",
        dataset=DatasetSpec(id="ds_test", plugin="abc", name="bottles"),
        model=ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl",
                        config={"hidden_size": 1536, "depth": 32, "num_heads": 24,
                                "chunk_length": 30, "state_dim": 14, "action_dim": 14}),
        trainer=TrainerSpec(id="trn_test", plugin="abc", batch_size=90, steps=75000,
                            learning_rate=1e-4, gpus=4),
    )
    cmd = build_train_command(spec, "/fake/abc")
    assert "uv" in cmd
    assert "run" in cmd
    assert "torchrun" in cmd
    assert "train.py" in cmd
    assert "--batch-size" in cmd
    assert "90" in cmd
    assert "--train-steps" in cmd
    assert "75000" in cmd


def test_build_train_command_idempotent():
    """Multiple calls produce identical results."""
    spec = ExperimentSpec(
        id="exp_test", name="test",
        dataset=DatasetSpec(id="ds_test", plugin="abc", name="bottles"),
        model=ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl",
                        config={"hidden_size": 1536}),
        trainer=TrainerSpec(id="trn_test", plugin="abc", batch_size=90, steps=75000,
                            learning_rate=1e-4, gpus=4),
    )
    results = [build_train_command(spec, "/fake/abc") for _ in range(10)]
    assert all(c == results[0] for c in results)
