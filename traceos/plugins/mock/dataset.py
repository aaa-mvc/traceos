"""MockDataset — deterministic fake data (SSGS I4)."""
import json
import random
from pathlib import Path
from traceos.adapter_sdk.base import DatasetAdapter

class MockDataset(DatasetAdapter):
    @property
    def adapter_id(self) -> str:
        return "mock"

    def download(self, spec) -> Path:
        num = getattr(spec, "params", {}).get("num_episodes", 5)
        cache = Path(getattr(spec, "cache_dir", "./cache")).expanduser().resolve()
        cache.mkdir(parents=True, exist_ok=True)
        rng = random.Random(42)
        for i in range(num):
            ep_dir = cache / "train_mock" / f"episode_{i:04d}"
            ep_dir.mkdir(parents=True, exist_ok=True)
            (ep_dir / "episode_metadata.json").write_text(
                json.dumps({"task_name": "mock_bottles", "cameras": ["top"], "num_steps": 100}))
            (ep_dir / "states_actions.bin").write_bytes(b"\x00" * 100 * 28 * 8)
        return cache

    def info(self, spec) -> dict:
        return {"name": "mock_bottles", "plugin": "mock", "format": "fake"}

    def validate(self, spec) -> list[str]:
        return []
