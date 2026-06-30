"""ABCEvaluator — wraps ABC eval_policy.py via subprocess."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from traceos.adapter_sdk.base import EvaluatorAdapter
from traceos.core.domain import EpisodeResult, EvaluationResult
from traceos.plugins.abc.param_map import build_eval_command


class ABCEvaluator(EvaluatorAdapter):
    """ABC evaluator adapter — calls eval_policy.py via subprocess.

    Parses ABC's summary.json and converts to EvaluationResult.
    """

    def __init__(self, abc_repo: str = ""):
        self._abc_repo = abc_repo

    @property
    def adapter_id(self) -> str:
        return "abc"

    def evaluate(
        self,
        run: Any,
        spec: Any,
        artifacts_dir: Path,
    ) -> dict:
        """Execute ABC evaluation.

        Args:
            run: Run dataclass.
            spec: EvaluationSpec dataclass.
            artifacts_dir: Directory for evaluation outputs.

        Returns:
            dict: EvaluationResult as dict.
        """
        artifacts_dir = Path(artifacts_dir)
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        # Determine checkpoint path
        checkpoint_dir = artifacts_dir.parent / "checkpoint" / "last.pt"
        if not checkpoint_dir.exists():
            # Try ABC cache default
            import os
            abc_cache = Path(os.environ.get("ABC_CACHE", "./cache"))
            checkpoint_dir = abc_cache / "bottles_75k.pt"

        cmd = build_eval_command(
            spec or _default_eval_spec(),
            str(checkpoint_dir),
            self._abc_repo,
        )

        # Point output to artifacts_dir
        import os
        env = os.environ.copy()
        cmd.extend(["--output-dir", str(artifacts_dir)])

        result = subprocess.run(
            cmd,
            cwd=self._abc_repo or None,
            capture_output=True,
            text=True,
            env=env,
            timeout=7200,  # 2 hours max
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"ABC eval_policy.py failed (exit {result.returncode}):\n{result.stderr}"
            )

        # Parse ABC's summary.json
        summary_path = artifacts_dir / "summary.json"
        if not summary_path.exists():
            # ABC outputs to a subdirectory
            for sub in artifacts_dir.iterdir():
                if sub.is_dir():
                    candidate = sub / "summary.json"
                    if candidate.exists():
                        summary_path = candidate
                        break

        if summary_path.exists():
            with open(summary_path) as f:
                raw = json.load(f)
            return _abc_to_evaluation_result(raw, getattr(run, "run_id", ""))

        # Fallback: return minimal result
        return {
            "run_id": getattr(run, "run_id", ""),
            "task_name": getattr(spec, "tasks", [{}])[0].get("name", "unknown") if hasattr(spec, "tasks") else "unknown",
            "success_rate": 0.0,
            "num_episodes": 0,
            "num_success": 0,
            "per_episode": [],
            "metrics": {},
            "video_paths": [],
        }

    def validate(self, spec) -> list[str]:
        """Validate ABC evaluation spec."""
        return []


def _default_eval_spec():
    """Return a minimal eval spec stub."""
    from traceos.core.domain import EvalTask, EvaluationSpec
    return EvaluationSpec(
        id="evl_stub", plugin="abc",
        tasks=[EvalTask(id="tsk_stub", name="put_bottles_sim", num_episodes=20, timeout_per_episode=120)],
        metrics=["success_rate"],
    )


def _abc_to_evaluation_result(raw: dict, run_id: str) -> dict:
    """Convert ABC summary.json dict to EvaluationResult dict."""
    success_rate = float(raw.get("success_rate", 0.0))
    num_success = int(raw.get("num_success", 0))
    # ABC summary.json may use different keys
    if "success_rate" not in raw:
        # Try alternative keys
        for key in ("mean_success", "avg_success_rate"):
            if key in raw:
                success_rate = float(raw[key])
                break

    return {
        "run_id": run_id,
        "task_name": raw.get("task_name", "unknown"),
        "success_rate": success_rate,
        "num_episodes": int(raw.get("num_episodes", raw.get("num_worlds", 0))),
        "num_success": num_success,
        "per_episode": raw.get("per_episode", []),
        "metrics": raw.get("metrics", raw),
        "video_paths": [],
    }
