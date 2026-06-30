"""EventStore — minimal JSONL append event persistence (RFC-0001 §11)."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from traceos.core.domain import Event, EventType


class EventStore:
    """Append-only JSONL event log.

    Each Run gets its own events.jsonl file in the run directory.
    Thread-safe for single-process use. No external dependencies.
    """

    def __init__(self, run_dir: Path):
        self._path = Path(run_dir) / "events.jsonl"

    def emit(self, event_type: EventType, run_id: str, experiment_id: str,
             payload: dict | None = None, parent_event_id: str | None = None) -> Event:
        """Emit a new event. Appends one JSON line to events.jsonl.

        Returns the created Event object.
        """
        event = Event(
            event_id=f"evt_{uuid.uuid4().hex[:12]}",
            event_type=event_type,
            run_id=run_id,
            experiment_id=experiment_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            payload=payload or {},
            parent_event_id=parent_event_id,
        )
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._path, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "event_id": event.event_id,
                "event_type": event.event_type.value,
                "run_id": event.run_id,
                "experiment_id": event.experiment_id,
                "timestamp": event.timestamp,
                "payload": event.payload,
                "parent_event_id": event.parent_event_id,
            }) + "\n")
        return event

    def read_all(self) -> list[dict]:
        """Read all events from this run's event log."""
        if not self._path.exists():
            return []
        events = []
        with open(self._path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        return events

    def count(self) -> int:
        """Return number of events in this run's log."""
        return len(self.read_all())
