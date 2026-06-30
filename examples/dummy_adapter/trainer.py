"""DummyTrainer — minimal adapter implementation proving SDK independence."""
import json
from pathlib import Path
from typing import Any
from traceos.adapter_sdk.base import TrainerAdapter

class DummyTrainer(TrainerAdapter):
    @property
    def adapter_id(self) -> str:
        return "dummy"
    def train(self, experiment_spec: Any, run: Any, artifacts_dir: Path) -> int:
        Path(artifacts_dir).mkdir(parents=True, exist_ok=True)
        (Path(artifacts_dir) / "metrics.jsonl").write_text(
            json.dumps({"step": 0, "loss": 0.5}) + "\n")
        (Path(artifacts_dir) / "checkpoint").mkdir(exist_ok=True)
        (Path(artifacts_dir) / "checkpoint" / "last.pt").write_text("dummy_weights")
        (Path(artifacts_dir) / "stdout.log").write_text("[Dummy] Done.\n")
        return 0
    def validate(self, spec) -> list[str]:
        return []
