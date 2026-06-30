"""Artifact layout tests — RFC-0004 compliance."""

import json
import tempfile
from pathlib import Path

from traceos.artifacts.layout import (
    create_run_layout,
    snapshot_config,
    resolve_checkpoint_path,
    resolve_summary_path,
)
from traceos.core.domain import DatasetSpec, ExperimentSpec, ModelSpec


def test_create_run_layout_creates_dirs():
    with tempfile.TemporaryDirectory() as tmp:
        dirs = create_run_layout(Path(tmp) / "run_test")
        for name in ("root", "checkpoint", "videos", "train", "eval"):
            assert dirs[name].exists(), f"Missing dir: {name}"


def test_snapshot_config_writes_json():
    with tempfile.TemporaryDirectory() as tmp:
        spec = ExperimentSpec(
            id="exp_test", name="test-exp",
            dataset=DatasetSpec(id="ds_test", plugin="abc", name="bottles"),
            model=ModelSpec(id="mdl_test", plugin="abc", architecture="dit-xl"),
        )
        dest = snapshot_config(spec, Path(tmp))
        assert dest.exists()
        data = json.loads(dest.read_text(encoding="utf-8"))
        assert data["name"] == "test-exp"
        assert data["dataset"]["plugin"] == "abc"


def test_resolve_checkpoint_returns_path():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = Path(tmp)
        ckpt_dir = run_dir / "train" / "checkpoint"
        ckpt_dir.mkdir(parents=True)
        (ckpt_dir / "last.pt").write_text("fake")
        path = resolve_checkpoint_path(run_dir)
        assert path.exists()


def test_resolve_summary_returns_path():
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = Path(tmp)
        eval_dir = run_dir / "eval"
        eval_dir.mkdir(parents=True)
        (eval_dir / "summary.json").write_text("{}")
        path = resolve_summary_path(run_dir)
        assert "summary.json" in str(path)
