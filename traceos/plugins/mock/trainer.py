"""MockTrainer — deterministic fake training (SSGS I4)."""
import json
import time
from pathlib import Path
from typing import Any
from traceos.adapter_sdk.base import TrainerAdapter

class MockTrainer(TrainerAdapter):
    @property
    def adapter_id(self) -> str:
        return "mock"

    def train(self, experiment_spec: Any, run: Any, artifacts_dir: Path) -> int:
        artifacts_dir = Path(artifacts_dir)
        artifacts_dir.mkdir(parents=True, exist_ok=True)
        duration = getattr(getattr(experiment_spec, "trainer", None), "params", {}).get(
            "fake_duration_seconds", 5)
        time.sleep(min(duration, 5))
        with open(artifacts_dir / "metrics.jsonl", "w") as f:
            for step in range(10):
                f.write(json.dumps({"step": step, "loss": 1.0 - step * 0.1}) + "\n")
        (artifacts_dir / "checkpoint").mkdir(exist_ok=True)
        (artifacts_dir / "checkpoint" / "last.pt").write_text("mock_checkpoint")
        (artifacts_dir / "stdout.log").write_text("[Mock] Training completed.\n")
        return 0

    def validate(self, spec) -> list[str]:
        return []
