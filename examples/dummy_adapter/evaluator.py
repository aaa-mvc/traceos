"""DummyEvaluator — minimal adapter implementation proving SDK independence."""
import json
from pathlib import Path
from typing import Any
from traceos.adapter_sdk.base import EvaluatorAdapter

class DummyEvaluator(EvaluatorAdapter):
    @property
    def adapter_id(self) -> str:
        return "dummy"
    def evaluate(self, run: Any, spec: Any, artifacts_dir: Path) -> dict:
        Path(artifacts_dir).mkdir(parents=True, exist_ok=True)
        result = {"run_id": getattr(run, "run_id", ""), "task_name": "dummy_task",
                  "success_rate": 0.99, "num_episodes": 3, "num_success": 3,
                  "per_episode": [{"episode_id": i, "success": True, "duration_s": 10}
                                  for i in range(3)],
                  "metrics": {"dummy_score": 0.99}, "video_paths": []}
        (Path(artifacts_dir) / "summary.json").write_text(json.dumps(result, indent=2))
        return result
    def validate(self, spec) -> list[str]:
        return []
