"""EventStore tests — SSGS I3 verification."""

import json
import tempfile
from pathlib import Path

from traceos.core.events import EventStore
from traceos.core.domain import EventType


def test_event_store_emit_appends():
    with tempfile.TemporaryDirectory() as tmp:
        store = EventStore(Path(tmp))
        e1 = store.emit(EventType.EXPERIMENT_CREATED, "run_1", "exp_1")
        e2 = store.emit(EventType.TRAINING_STARTED, "run_1", "exp_1")
        assert e1.event_id.startswith("evt_")
        assert e2.event_id.startswith("evt_")
        assert store.count() == 2


def test_event_store_read_all():
    with tempfile.TemporaryDirectory() as tmp:
        store = EventStore(Path(tmp))
        store.emit(EventType.EXPERIMENT_CREATED, "run_1", "exp_1")
        store.emit(EventType.RUN_COMPLETED, "run_1", "exp_1",
                   payload={"result": "ok"})
        events = store.read_all()
        assert len(events) == 2
        assert events[0]["event_type"] == "experiment.created"
        assert events[1]["payload"]["result"] == "ok"


def test_event_store_timestamps_monotonic():
    """I3: Event timestamps must be monotonically increasing."""
    with tempfile.TemporaryDirectory() as tmp:
        store = EventStore(Path(tmp))
        store.emit(EventType.EXPERIMENT_CREATED, "run_1", "exp_1")
        store.emit(EventType.TRAINING_STARTED, "run_1", "exp_1")
        store.emit(EventType.TRAINING_COMPLETED, "run_1", "exp_1")
        events = store.read_all()
        ts = [e["timestamp"] for e in events]
        assert ts == sorted(ts), f"Timestamps not monotonic: {ts}"


def test_event_store_empty():
    with tempfile.TemporaryDirectory() as tmp:
        store = EventStore(Path(tmp))
        assert store.count() == 0
        assert store.read_all() == []


def test_event_store_full_lifecycle():
    """I3: A complete run must produce all lifecycle events."""
    with tempfile.TemporaryDirectory() as tmp:
        store = EventStore(Path(tmp))
        rid, eid = "run_test", "exp_test"
        expected = [
            EventType.EXPERIMENT_CREATED,
            EventType.DATASET_DOWNLOAD_STARTED,
            EventType.DATASET_DOWNLOAD_COMPLETED,
            EventType.DATASET_PREPARED,
            EventType.TRAINING_STARTED,
            EventType.CHECKPOINT_SAVED,
            EventType.TRAINING_COMPLETED,
            EventType.EVALUATION_STARTED,
            EventType.EVALUATION_EPISODE_COMPLETED,
            EventType.EVALUATION_COMPLETED,
            EventType.RUN_COMPLETED,
        ]
        for et in expected:
            store.emit(et, rid, eid)
        events = store.read_all()
        emitted_types = [e["event_type"] for e in events]
        for et in expected:
            assert et.value in emitted_types, f"Missing event: {et.value}"


def test_event_store_payload():
    with tempfile.TemporaryDirectory() as tmp:
        store = EventStore(Path(tmp))
        store.emit(EventType.TRAINING_PROGRESS, "run_1", "exp_1",
                   payload={"step": 1000, "loss": 0.15})
        events = store.read_all()
        assert events[0]["payload"]["step"] == 1000
        assert events[0]["payload"]["loss"] == 0.15


def test_event_store_parent_link():
    with tempfile.TemporaryDirectory() as tmp:
        store = EventStore(Path(tmp))
        parent = store.emit(EventType.TRAINING_STARTED, "run_1", "exp_1")
        child = store.emit(EventType.CHECKPOINT_SAVED, "run_1", "exp_1",
                           parent_event_id=parent.event_id)
        events = store.read_all()
        assert events[1]["parent_event_id"] == parent.event_id
