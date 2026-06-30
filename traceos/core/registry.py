"""RunRegistry — JSON-file-based experiment index (RFC-0004).

Manages outputs/index.json: the master catalog of all Runs.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


class RunRegistry:
    """Lightweight experiment registry backed by a JSON file.

    Zero external dependencies. Queryable by status, plugin, or date.
    """

    def __init__(self, root: Path | str = "outputs"):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self._index_path = self.root / "index.json"
        self._load()

    def _load(self) -> list[dict]:
        if self._index_path.exists():
            return json.loads(self._index_path.read_text(encoding="utf-8"))
        return []

    def _save(self, data: list[dict]) -> None:
        self._index_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    # ── CRUD ──────────────────────────────────────────────

    def register(self, run_id: str, experiment_id: str, name: str,
                 plugin: str, success_rate: float | None = None,
                 num_events: int = 0) -> dict:
        """Register a completed Run in the master index."""
        entries = self._load()
        entry = {
            "run_id": run_id,
            "experiment_id": experiment_id,
            "name": name,
            "plugin": plugin,
            "status": "completed",
            "success_rate": success_rate,
            "num_events": num_events,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        entries.append(entry)
        self._save(entries)
        return entry

    def get(self, run_id: str) -> dict | None:
        """Get a single Run by ID."""
        for entry in self._load():
            if entry["run_id"] == run_id:
                return entry
        return None

    def list(self, limit: int = 50, status: str | None = None,
             plugin: str | None = None) -> list[dict]:
        """List Runs, optionally filtered."""
        entries = self._load()
        if status:
            entries = [e for e in entries if e.get("status") == status]
        if plugin:
            entries = [e for e in entries if e.get("plugin") == plugin]
        # Most recent first
        entries = sorted(entries, key=lambda e: e.get("created_at", ""), reverse=True)
        return entries[:limit]

    def delete(self, run_id: str) -> bool:
        """Delete a Run from the index. Returns True if found and removed."""
        entries = self._load()
        new_entries = [e for e in entries if e["run_id"] != run_id]
        if len(new_entries) == len(entries):
            return False
        self._save(new_entries)
        return True

    def clean(self, before_date: str | None = None, dry_run: bool = False) -> list[str]:
        """List Runs that would be cleaned. If not dry_run, actually remove them."""
        entries = self._load()
        to_remove = []
        keep = []
        for e in entries:
            created = e.get("created_at", "")
            if before_date and created < before_date:
                to_remove.append(e)
            else:
                keep.append(e)
        if not dry_run:
            self._save(keep)
        return [e["run_id"] for e in to_remove]

    def count(self) -> int:
        return len(self._load())
