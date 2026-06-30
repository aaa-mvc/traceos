"""ABCTrainer — wraps ABC train.py via subprocess."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Any

from traceos.adapter_sdk.base import TrainerAdapter
from traceos.core.domain import ExperimentSpec, Run, Event, EventType
from traceos.plugins.abc.param_map import build_train_command


class ABCTrainer(TrainerAdapter):
    """ABC trainer adapter — calls train.py via subprocess.

    CRITICAL: Does NOT import or modify any ABC code.
    Communication is through CLI args and exit codes only.
    """

    def __init__(self, abc_repo: str = ""):
        self._abc_repo = abc_repo

    @property
    def adapter_id(self) -> str:
        return "abc"

    def train(
        self,
        experiment_spec: Any,
        run: Any,
        artifacts_dir: Path,
    ) -> int:
        """Execute ABC training.

        Args:
            experiment_spec: ExperimentSpec dataclass.
            run: Run dataclass.
            artifacts_dir: Directory for stdout/stderr logs.

        Returns:
            int: Exit code. 0 = success.
        """
        artifacts_dir = Path(artifacts_dir)
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        cmd = build_train_command(experiment_spec, self._abc_repo)

        stdout_log = artifacts_dir / "stdout.log"
        stderr_log = artifacts_dir / "stderr.log"

        start_time = time.time()
        with open(stdout_log, "w") as out, open(stderr_log, "w") as err:
            # Enable ABC_CACHE env var to point to experiment's cache dir
            import os
            env = os.environ.copy()
            cache_dir = getattr(getattr(experiment_spec, "dataset", None), "cache_dir", "./cache")
            env["ABC_CACHE"] = str(Path(cache_dir).expanduser().resolve())

            result = subprocess.run(
                cmd,
                cwd=self._abc_repo or None,
                stdout=out,
                stderr=err,
                env=env,
                timeout=86400,  # 24 hours max
            )

        elapsed = time.time() - start_time

        # Move checkpoint to standard location
        # ABC saves to cache/finetune_checkpoints/last.pt
        abc_cache = Path(env.get("ABC_CACHE", "./cache"))
        abc_checkpoint = abc_cache / "finetune_checkpoints" / "last.pt"
        if abc_checkpoint.exists():
            checkpoints_dir = artifacts_dir / "checkpoint"
            checkpoints_dir.mkdir(parents=True, exist_ok=True)
            import shutil
            shutil.copy(abc_checkpoint, checkpoints_dir / "last.pt")

        return result.returncode

    def validate(self, spec) -> list[str]:
        """Validate ABC trainer spec."""
        errors = []
        if getattr(spec, "gpus", 0) < 1:
            errors.append("trainer.gpus must be >= 1 for ABC training")
        return errors
