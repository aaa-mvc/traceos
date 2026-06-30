"""MockEvaluator — deterministic fake evaluation (SSGS I4)."""
import json
import random
from pathlib import Path
from typing import Any
from traceos.adapter_sdk.base import EvaluatorAdapter

class MockEvaluator(EvaluatorAdapter):
    @property
    def adapter_id(self) -> str:
        return "mock"

    def evaluate(self, run: Any, spec: Any, artifacts_dir: Path) -> dict:
        artifacts_dir = Path(artifacts_dir)
        artifacts_dir.mkdir(parents=True, exist_ok=True)
        rng = random.Random(42)
        num_episodes = 5
        success_rate = 0.85
        if spec and hasattr(spec, "tasks") and spec.tasks:
            num_episodes = spec.tasks[0].num_episodes
            success_rate = spec.tasks[0].params.get("fake_success_rate", 0.85)
        num_success = int(num_episodes * success_rate)
        per_episode = [{"episode_id": i, "success": i < num_success,
                         "duration_s": rng.uniform(10, 30),
                         "metrics": {"reward": rng.uniform(0, 1)}}
                        for i in range(num_episodes)]
        result = {"run_id": getattr(run, "run_id", ""), "task_name": "mock_sim",
                  "success_rate": success_rate, "num_episodes": num_episodes,
                  "num_success": num_success, "per_episode": per_episode,
                  "metrics": {"mock_metric": 0.85}, "video_paths": []}
        (artifacts_dir / "summary.json").write_text(json.dumps(result, indent=2))
        return result

    def validate(self, spec) -> list[str]:
        return []
