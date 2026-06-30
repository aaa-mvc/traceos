"""RunRegistry tests — CRUD operations."""

import tempfile
from pathlib import Path

from traceos.core.registry import RunRegistry


def test_registry_register_and_list():
    with tempfile.TemporaryDirectory() as tmp:
        reg = RunRegistry(tmp)
        reg.register("run_1", "exp_1", "test1", "mock", success_rate=0.85, num_events=10)
        reg.register("run_2", "exp_2", "test2", "abc", success_rate=0.92, num_events=12)
        runs = reg.list()
        assert len(runs) == 2
        assert runs[0]["run_id"] == "run_2"  # Most recent first


def test_registry_get():
    with tempfile.TemporaryDirectory() as tmp:
        reg = RunRegistry(tmp)
        reg.register("run_1", "exp_1", "test", "mock")
        entry = reg.get("run_1")
        assert entry["name"] == "test"
        assert reg.get("nonexistent") is None


def test_registry_filter_by_plugin():
    with tempfile.TemporaryDirectory() as tmp:
        reg = RunRegistry(tmp)
        reg.register("run_1", "exp_1", "t1", "mock")
        reg.register("run_2", "exp_2", "t2", "abc")
        assert len(reg.list(plugin="mock")) == 1
        assert len(reg.list(plugin="abc")) == 1


def test_registry_delete():
    with tempfile.TemporaryDirectory() as tmp:
        reg = RunRegistry(tmp)
        reg.register("run_1", "exp_1", "test", "mock")
        assert reg.delete("run_1") is True
        assert reg.delete("run_1") is False
        assert reg.count() == 0


def test_registry_clean():
    with tempfile.TemporaryDirectory() as tmp:
        reg = RunRegistry(tmp)
        reg.register("run_1", "exp_1", "old", "mock")
        reg.register("run_2", "exp_2", "new", "mock")
        removed = reg.clean(before_date="2099-01-01", dry_run=False)
        assert len(removed) == 2
        assert reg.count() == 0


def test_registry_clean_dry_run():
    with tempfile.TemporaryDirectory() as tmp:
        reg = RunRegistry(tmp)
        reg.register("run_1", "exp_1", "test", "mock")
        removed = reg.clean(before_date="2099-01-01", dry_run=True)
        assert len(removed) == 1
        assert reg.count() == 1  # Not actually deleted


def test_registry_persistence():
    with tempfile.TemporaryDirectory() as tmp:
        reg1 = RunRegistry(tmp)
        reg1.register("run_1", "exp_1", "test", "mock")
        # New instance reads same file
        reg2 = RunRegistry(tmp)
        assert reg2.count() == 1
