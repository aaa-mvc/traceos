"""Domain models — all dataclasses per RFC-0001."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


# ── ID Prefixes ────────────────────────────────────────────

EXP_PREFIX = "exp_"
RUN_PREFIX = "run_"
DS_PREFIX = "ds_"
MDL_PREFIX = "mdl_"
ENV_PREFIX = "env_"
TRN_PREFIX = "trn_"
EVL_PREFIX = "evl_"
ANL_PREFIX = "anl_"
ART_PREFIX = "art_"
RPT_PREFIX = "rpt_"
EVT_PREFIX = "evt_"
TSK_PREFIX = "tsk_"
CAP_PREFIX = "cap_"
MET_PREFIX = "met_"


# ── Enums ──────────────────────────────────────────────────

class RunStatus(str, Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    TRAINING = "training"
    EVALUATING = "evaluating"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


class EventType(str, Enum):
    EXPERIMENT_CREATED = "experiment.created"
    EXPERIMENT_VALIDATED = "experiment.validated"
    DATASET_DOWNLOAD_STARTED = "dataset.download.started"
    DATASET_DOWNLOAD_PROGRESS = "dataset.download.progress"
    DATASET_DOWNLOAD_COMPLETED = "dataset.download.completed"
    DATASET_DOWNLOAD_FAILED = "dataset.download.failed"
    DATASET_PREPARED = "dataset.prepared"
    TRAINING_STARTED = "training.started"
    TRAINING_PROGRESS = "training.progress"
    CHECKPOINT_SAVED = "training.checkpoint_saved"
    TRAINING_COMPLETED = "training.completed"
    TRAINING_FAILED = "training.failed"
    EVALUATION_STARTED = "evaluation.started"
    EVALUATION_EPISODE_COMPLETED = "evaluation.episode_completed"
    EVALUATION_COMPLETED = "evaluation.completed"
    EVALUATION_FAILED = "evaluation.failed"
    REPORT_GENERATED = "report.generated"
    ANALYSIS_COMPLETED = "analysis.completed"
    RUN_COMPLETED = "run.completed"
    RUN_FAILED = "run.failed"


# ── Spec Dataclasses (RFC-0001 §1-9) ──────────────────────

@dataclass
class DatasetSize:
    episodes: int
    hours: float
    bytes: int


@dataclass
class DatasetLineage:
    source_url: str
    downloaded_at: str
    checksum: str


@dataclass
class DatasetSpec:
    id: str
    plugin: str
    name: str
    version: str = "latest"
    format: str = "mcap"
    splits: list[str] = field(default_factory=lambda: ["train", "val"])
    size: DatasetSize | None = None
    cache_dir: str = "./cache"
    params: dict[str, Any] = field(default_factory=dict)
    lineage: DatasetLineage | None = None


@dataclass
class ModelInputSpec:
    state_dim: int = 14
    camera_keys: list[str] = field(default_factory=lambda: ["top", "left", "right"])
    image_size: tuple[int, int] = (224, 224)


@dataclass
class ModelOutputSpec:
    action_dim: int = 14
    chunk_length: int = 30


@dataclass
class ModelLineage:
    source_url: str = ""
    downloaded_at: str = ""
    checksum: str = ""


@dataclass
class ModelSpec:
    id: str
    plugin: str
    architecture: str
    checkpoint: str | None = None
    config: dict[str, Any] = field(default_factory=dict)
    input_spec: ModelInputSpec | None = None
    output_spec: ModelOutputSpec | None = None
    lineage: ModelLineage | None = None


@dataclass
class RobotSpec:
    name: str = ""
    dof: int = 0
    gripper: str = ""
    urdf_path: str | None = None


@dataclass
class CameraSpec:
    name: str = ""
    width: int = 224
    height: int = 224
    fps: int = 30


@dataclass
class EnvironmentSpec:
    id: str
    type: str = "sim"
    simulator: str | None = None
    robot: RobotSpec | None = None
    scene: str | None = None
    cameras: list[CameraSpec] = field(default_factory=list)
    randomization: dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizerSpec:
    type: str = "adamw"
    beta1: float = 0.9
    beta2: float = 0.95
    weight_decay: float = 0.01


@dataclass
class SchedulerSpec:
    type: str = "linear_warmup"
    warmup_steps: int = 1000


@dataclass
class EarlyStoppingSpec:
    patience: int = 10
    metric: str = "val_loss"


@dataclass
class TrainerSpec:
    id: str
    plugin: str
    batch_size: int = 90
    steps: int = 75000
    learning_rate: float = 1e-4
    gpus: int = 8
    mixed_precision: str = "bf16"
    optimizer: OptimizerSpec = field(default_factory=OptimizerSpec)
    scheduler: SchedulerSpec = field(default_factory=SchedulerSpec)
    log_interval: int = 20
    save_interval: int = 5000
    val_interval: int = 2500
    early_stopping: EarlyStoppingSpec | None = None
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class EvalTask:
    id: str
    name: str
    type: str = "sim"
    num_episodes: int = 20
    timeout_per_episode: int = 120
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class EvaluationSpec:
    id: str
    plugin: str
    tasks: list[EvalTask] = field(default_factory=list)
    save_video: bool = True
    seed: int = 20260511
    metrics: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class CapabilityDimension:
    """Immutable capability dimension definition (RFC-0001).

    Frozen to prevent runtime mutation of schema-derived objects.
    """
    id: str
    name: str
    label: str
    description: str = ""
    weight: float = 0.0
    metrics: list[str] = field(default_factory=list)


@dataclass
class AnalysisSpec:
    id: str = ""
    capability_schema: str = "robotics"
    dimensions: list[CapabilityDimension] = field(default_factory=list)
    failure_taxonomy: str | None = None
    radar: bool = True
    comparison_baselines: list[str] = field(default_factory=list)
    trend_window: int = 10


@dataclass
class ArtifactSpec:
    checkpoint: bool = True
    videos: bool = True
    metrics: bool = True
    logs: bool = True
    summary: bool = True
    report: bool = True
    analysis: bool = True
    retention_days: int = 90


@dataclass
class MetadataSpec:
    id: str
    tags: list[str] = field(default_factory=list)
    authors: list[str] = field(default_factory=list)
    project: str = ""
    priority: str = "normal"
    notes: str = ""
    custom: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExperimentSpec:
    id: str
    name: str
    description: str = ""
    version: str = "1.0.0"
    created: str = ""
    dataset: DatasetSpec = field(default_factory=lambda: DatasetSpec(id="", plugin="", name=""))
    model: ModelSpec = field(default_factory=lambda: ModelSpec(id="", plugin="", architecture=""))
    environment: EnvironmentSpec = field(default_factory=lambda: EnvironmentSpec(id=""))
    trainer: TrainerSpec = field(default_factory=lambda: TrainerSpec(id="", plugin=""))
    evaluation: EvaluationSpec = field(default_factory=lambda: EvaluationSpec(id="", plugin=""))
    analysis: AnalysisSpec = field(default_factory=AnalysisSpec)
    artifacts: ArtifactSpec = field(default_factory=ArtifactSpec)
    metadata: MetadataSpec = field(default_factory=lambda: MetadataSpec(id=""))


# ── Runtime Objects ────────────────────────────────────────

@dataclass
class ArtifactSet:
    run_dir: Path = field(default_factory=Path)
    config_snapshot: Path | None = None
    checkpoint: Path | None = None
    videos: list[Path] = field(default_factory=list)
    metrics: Path | None = None
    stdout_log: Path | None = None
    stderr_log: Path | None = None
    summary: Path | None = None
    report: Path | None = None
    analysis: Path | None = None


@dataclass
class EpisodeResult:
    episode_id: int = 0
    success: bool = False
    duration_s: float = 0.0
    metrics: dict[str, float] = field(default_factory=dict)


@dataclass
class EvaluationResult:
    run_id: str = ""
    task_name: str = ""
    success_rate: float = 0.0
    num_episodes: int = 0
    num_success: int = 0
    per_episode: list[EpisodeResult] = field(default_factory=list)
    metrics: dict[str, float] = field(default_factory=dict)
    video_paths: list[Path] = field(default_factory=list)


@dataclass
class CapabilityScore:
    capability_id: str = ""
    label: str = ""
    value: float = 0.0
    confidence: float = 0.0
    evidence_count: int = 0
    metrics: dict[str, float] = field(default_factory=dict)


@dataclass
class FailureTaxonomy:
    schema: str = ""
    total_failures: int = 0
    categories: dict[str, int] = field(default_factory=dict)
    per_episode: list[dict] = field(default_factory=list)


@dataclass
class ComparisonDimension:
    name: str = ""
    baseline_value: float = 0.0
    current_value: float = 0.0
    delta: float = 0.0
    delta_pct: float = 0.0
    winner: str = "tie"


@dataclass
class ComparisonData:
    baseline_run_id: str = ""
    dimensions: list[ComparisonDimension] = field(default_factory=list)


@dataclass
class TrendData:
    runs: list[str] = field(default_factory=list)
    series: dict[str, list[float]] = field(default_factory=dict)


@dataclass
class Recommendation:
    priority: str = "medium"
    category: str = ""
    description: str = ""
    evidence: str = ""


@dataclass
class AnalysisObject:
    analysis_id: str = ""
    run_id: str = ""
    experiment_id: str = ""
    generated_at: str = ""
    capability: dict[str, CapabilityScore] = field(default_factory=dict)
    failure: FailureTaxonomy = field(default_factory=FailureTaxonomy)
    comparison: ComparisonData | None = None
    trend: TrendData | None = None
    recommendations: list[Recommendation] = field(default_factory=list)


@dataclass
class Event:
    event_id: str = ""
    event_type: EventType = EventType.RUN_COMPLETED
    run_id: str = ""
    experiment_id: str = ""
    timestamp: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    parent_event_id: str | None = None


@dataclass
class Run:
    run_id: str = ""
    experiment_id: str = ""
    status: RunStatus = RunStatus.PENDING
    started_at: str = ""
    finished_at: str | None = None
    artifacts: ArtifactSet | None = None
    evaluation: EvaluationResult | None = None
    analysis: AnalysisObject | None = None
    error: str | None = None
