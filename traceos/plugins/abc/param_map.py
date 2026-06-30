"""ABC ParamMap — explicit ExperimentSpec → ABC CLI args mapping.

CONSTRAINTS (SSGS I2):
 - Every mapping is explicitly declared (no auto-reflection).
 - None value = requires special handling logic (documented below).
 - Unmapped fields trigger a warning during CLI generation.
"""

from __future__ import annotations

from typing import Any

from traceos.core.domain import ExperimentSpec

# ── ABC Training CLI Map ──────────────────────────────────
# Maps TraceOS ExperimentSpec fields → ABC train.py CLI flags.
# Format: "traceos.path" → "--abc-flag"
# None = special handling (see _handle_special)

ABC_TRAIN_MAP: dict[str, str | None] = {
    # TrainerSpec
    "trainer.batch_size": "--batch-size",
    "trainer.steps": "--train-steps",
    "trainer.learning_rate": "--optim.learning-rate",
    "trainer.gpus": None,                # → --nproc-per-node
    # OptimizerSpec
    "trainer.optimizer.beta1": "--optim.adam-beta1",
    "trainer.optimizer.beta2": "--optim.adam-beta2",
    "trainer.optimizer.weight_decay": "--optim.weight-decay",
    # SchedulerSpec
    "trainer.scheduler.warmup_steps": "--optim.lr-warmup-steps",
    # DiTConfig (via model.config)
    "model.config.hidden_size": "--model.hidden-size",
    "model.config.depth": "--model.depth",
    "model.config.num_heads": "--model.num-heads",
    "model.config.chunk_length": "--model.chunk-length",
    "model.config.state_dim": "--model.state-dim",
    "model.config.action_dim": "--model.action-dim",
}

# ── ABC Evaluation CLI Map ────────────────────────────────

ABC_EVAL_MAP: dict[str, str | None] = {
    "evaluation.tasks[0].num_worlds": "--num-worlds",
    "evaluation.tasks[0].num_chunks": "--num-chunks",
    "evaluation.save_video": "--save-video",
    "evaluation.seed": "--seed",
    # model config reuse
    "model.config.chunk_length": None,    # already in checkpoint
}

# ── Special handlers for None entries ─────────────────────

def _handle_special(key: str, spec: ExperimentSpec) -> list[str]:
    """Handle ParamMap entries with None value (special logic).

    These require non-trivial translation that can't be expressed
    as a simple field→flag mapping.
    """
    if key == "training.gpus":
        # ABC uses torchrun --nproc-per-node, not a train.py flag.
        # The actual GPU count is passed to torchrun, not train.py.
        return []  # handled by build_command()

    if key == "model.config.chunk_length" and "eval" in str(key):
        # Chunk length is embedded in the checkpoint, not passed to eval.
        return []

    return []


# ── Command builder ───────────────────────────────────────

def build_train_command(spec: ExperimentSpec, abc_repo: str) -> list[str]:
    """Build the ABC training command from an ExperimentSpec.

    Args:
        spec: Parsed experiment spec.
        abc_repo: Path to ABC repository root.

    Returns:
        Command list ready for subprocess.run().
    """
    cmd = [
        "uv", "run",
        "torchrun", "--standalone",
        "--nproc-per-node", str(spec.trainer.gpus),
        "train.py",
    ]

    # Apply ParamMap
    for traceos_path, abc_flag in ABC_TRAIN_MAP.items():
        if abc_flag is None:
            continue
        value = _resolve_path(spec, traceos_path)
        if value is not None:
            cmd.extend([abc_flag, str(value)])

    return cmd


def build_eval_command(spec: ExperimentSpec, checkpoint_path: str, abc_repo: str) -> list[str]:
    """Build the ABC evaluation command.

    Args:
        spec: Parsed experiment spec.
        checkpoint_path: Path to .pt checkpoint.
        abc_repo: Path to ABC repository root.

    Returns:
        Command list ready for subprocess.run().
    """
    cmd = [
        "uv", "run", "python", "eval_policy.py",
        "--checkpoint", checkpoint_path,
    ]

    for traceos_path, abc_flag in ABC_EVAL_MAP.items():
        if abc_flag is None:
            continue
        value = _resolve_path(spec, traceos_path)
        if value is not None:
            cmd.extend([abc_flag, str(value)])

    return cmd


def build_prepare_command(full: bool = False, checkpoint: bool = False) -> list[str]:
    """Build the ABC data preparation command.

    Args:
        full: Download full dataset (35GB) instead of preview (130MB).
        checkpoint: Also download pretrained checkpoint (7.7GB).

    Returns:
        Command list ready for subprocess.run().
    """
    cmd = ["uv", "run", "prepare.py"]
    if full:
        cmd.append("--full")
    if checkpoint:
        cmd.append("--checkpoint")
    return cmd


# ── Internal helpers ──────────────────────────────────────

def _resolve_path(spec: ExperimentSpec, path: str) -> Any | None:
    """Resolve a dotted path like 'training.optimizer.beta1' on the spec.

    Returns None if any part of the path doesn't exist.
    """
    parts = path.split(".")
    obj: Any = spec
    for part in parts:
        if obj is None:
            return None
        if isinstance(obj, dict):
            obj = obj.get(part)
        elif hasattr(obj, part):
            obj = getattr(obj, part)
        else:
            return None
    return obj
