# RFC-0001: Experiment Specification v1.0

> **Status**: Accepted (Gate 0)
> **Sprint**: 0
> **Date**: 2026-06-29
> **SSOT**: Yes — this document is the Single Source of Truth for all TraceOS modules.

---

## 0. Definition

> **Experiment** is a First-class Object in TraceOS. It has a unique ID, standardized structure, complete lifecycle, and is comparable, versionable, shareable, searchable, reproducible, and analyzable by agents.

An Experiment's role in TraceOS is equivalent to: Git Commit in Git, Docker Image in containers, Kubernetes Pod in orchestration.

---

## 1. Top-Level Structure

```yaml
experiment:
  id: "exp_3f7a8b2c"
  name: "abc-bottles-v1"
  description: "..."
  version: "1.0.0"
  created: "2026-06-29T10:00:00Z"

  dataset:     {...}   # §2
  model:       {...}   # §3
  environment: {...}   # §4
  trainer:     {...}   # §5
  evaluation:  {...}   # §6
  analysis:    {...}   # §7
  artifacts:   {...}   # §8
  metadata:    {...}   # §9
```

---

## 2. DatasetSpec

```python
@dataclass
class DatasetSpec:
    id: str                     # UUID7 "ds_..."
    plugin: str                 # "abc" | "lerobot" | "openx"
    name: str
    version: str = "latest"
    format: str                 # "mcap" | "hdf5" | "tfrecord"
    splits: list[str]           # ["train", "val"]
    size: DatasetSize | None
    cache_dir: str = "./cache"
    params: dict = {}
    lineage: DatasetLineage | None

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
```

---

## 3. ModelSpec

```python
@dataclass
class ModelSpec:
    id: str                     # UUID7 "mdl_..."
    plugin: str
    architecture: str
    checkpoint: str | None
    config: dict = {}
    input_spec: ModelInputSpec | None
    output_spec: ModelOutputSpec | None
    lineage: ModelLineage | None

@dataclass
class ModelInputSpec:
    state_dim: int
    camera_keys: list[str]
    image_size: tuple[int, int]

@dataclass
class ModelOutputSpec:
    action_dim: int
    chunk_length: int
```

---

## 4. EnvironmentSpec

```python
@dataclass
class EnvironmentSpec:
    id: str                     # UUID7 "env_..."
    type: str                   # "sim" | "real" | "sim+real"
    simulator: str | None       # "mujoco" | "isaac"
    robot: RobotSpec | None
    scene: str | None
    cameras: list[CameraSpec]
    randomization: dict = {}

@dataclass
class RobotSpec:
    name: str
    dof: int
    gripper: str
    urdf_path: str | None

@dataclass
class CameraSpec:
    name: str
    width: int
    height: int
    fps: int
```

---

## 5. TrainerSpec

```python
@dataclass
class TrainerSpec:
    id: str                     # UUID7 "trn_..."
    plugin: str
    batch_size: int
    steps: int
    learning_rate: float
    gpus: int
    mixed_precision: str = "bf16"
    optimizer: OptimizerSpec
    scheduler: SchedulerSpec
    log_interval: int = 20
    save_interval: int = 5000
    val_interval: int = 2500
    early_stopping: EarlyStoppingSpec | None
    params: dict = {}
```

---

## 6. EvaluationSpec

```python
@dataclass
class EvaluationSpec:
    id: str                     # UUID7 "evl_..."
    plugin: str
    tasks: list[EvalTask]
    save_video: bool = True
    seed: int = 20260511
    metrics: list[str]

@dataclass
class EvalTask:
    id: str
    name: str
    type: str                   # "sim" | "real" | "benchmark"
    num_episodes: int
    timeout_per_episode: int
    params: dict = {}
```

---

## 7. AnalysisSpec

```python
@dataclass
class AnalysisSpec:
    id: str                     # UUID7 "anl_..."
    capability_schema: str      # "robotics" | "agent" | "ocr" | "llm"
    dimensions: list[CapabilityDimension]
    failure_taxonomy: str | None
    radar: bool = True
    comparison_baselines: list[str] = []
    trend_window: int = 10

@dataclass
class CapabilityDimension:
    id: str
    name: str
    label: str
    description: str
    weight: float               # 0.0~1.0
    metrics: list[str]
```

---

## 8. ArtifactSpec

```python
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
```

---

## 9. MetadataSpec

```python
@dataclass
class MetadataSpec:
    id: str                     # UUID7 "met_..."
    tags: list[str]
    authors: list[str]
    project: str
    priority: str = "normal"
    notes: str = ""
    custom: dict = {}
```

---

## 10. ID System

All entities have UUID7 (time-sortable).

| Entity | Prefix | Example |
|--------|--------|---------|
| Experiment | `exp_` | `exp_3f7a8b2c1d4e` |
| Run | `run_` | `run_5a1b9c3e7f2d` |
| Dataset | `ds_` | `ds_8c2d4f6a1b3e` |
| Model | `mdl_` | `mdl_2e7f3a9c5d1b` |
| ArtifactSet | `art_` | `art_6d1b4e8f2a3c` |
| Report | `rpt_` | `rpt_4a9c1e3f7b2d` |
| Event | `evt_` | `evt_7b3d5f1a9c2e` |

### Experiment Graph

```
Experiment (exp_)
├── Run 1 (run_001)
│   ├── ArtifactSet (art_001)
│   │   ├── checkpoint.pt
│   │   ├── videos/
│   │   └── summary.json
│   ├── Analysis (anl_001)
│   └── Events: [evt_001, evt_002, ...]
├── Run 2 (run_002)
│   └── ...
└── Run 3 (run_003)
    └── ...
```

---

## 11. Event Schema

Every state change is an Event.

```python
class EventType(Enum):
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

@dataclass
class Event:
    event_id: str            # UUID7
    event_type: EventType
    run_id: str
    experiment_id: str
    timestamp: str           # ISO 8601
    payload: dict
    parent_event_id: str | None
```

### Design Rationale

- Dashboard / Agent / Web UI consume Event Stream, not Python objects
- Events are the audit trail — every state change is timestamped and queryable
- Complete Event Log can replay a Run's full history
- Follows the pattern of GitHub Actions, MLflow, Kubernetes

---

## 12. Capability Abstract Model

Capability is **not hardcoded to robotics**. Domain knowledge lives in Schema layer; Engine layer is invariant.

```
Capability          ← abstract concept (domain-agnostic)
    ↓
Metric              ← measurable dimension (unit, range)
    ↓
Score               ← measured value (confidence, evidence)
    ↓
Evidence            ← raw data reference (video, metric, log, trajectory)
```

```python
@dataclass
class Capability:
    id: str
    name: str
    label: str
    description: str
    domain: str              # "robotics" | "agent" | "ocr" | "llm" | "audio"
    category: str            # "execution" | "perception" | "planning" | "safety"

@dataclass
class Metric:
    id: str
    capability_id: str
    name: str
    unit: str
    range_min: float
    range_max: float
    higher_is_better: bool

@dataclass
class Score:
    metric_id: str
    run_id: str
    value: float
    normalized: float        # 0.0~1.0
    confidence: float
    evidence: list[Evidence]

@dataclass
class Evidence:
    source: str              # "summary.json" | "world_005.mp4"
    type: str                # "video" | "metric" | "log" | "trajectory"
    location: str            # relative path in artifacts/
    description: str
```

### Domain Schema Example

```yaml
# Robotics domain
domain: robotics
capabilities:
  - { id: cap_success, label: "成功率", metrics: [met_success_rate] }
  - { id: cap_precision, label: "动作精度", metrics: [met_trajectory_smoothness] }
  - { id: cap_speed, label: "执行速度", metrics: [met_episode_duration] }
  - { id: cap_robustness, label: "鲁棒性", metrics: [met_success_variance] }

# Agent domain (swap Schema, Engine unchanged)
domain: agent
capabilities:
  - { id: cap_task_completion, label: "任务完成", metrics: [met_success_rate] }
  - { id: cap_reasoning, label: "推理质量", metrics: [met_accuracy, met_hallucination_rate] }
  - { id: cap_tool_use, label: "工具使用", metrics: [met_tool_accuracy] }
```

---

## 13. Experiment Lifecycle

```
CREATED → VALIDATED → PREPARING → TRAINING → EVALUATING → ANALYZING → COMPLETED
   │         │           │           │           │            │            │
   └── any stage can transition to FAILED (with error payload)
```

| Stage | Entry Event | Exit Event | Recoverable |
|-------|-------------|------------|-------------|
| CREATED | experiment.created | experiment.validated | — |
| PREPARING | dataset.download.started | dataset.prepared | ✅ |
| TRAINING | training.started | training.completed | ✅ (resume) |
| EVALUATING | evaluation.started | evaluation.completed | ✅ (retry) |
| ANALYZING | — | analysis.completed | ✅ |
| COMPLETED | run.completed | — | — |
| FAILED | (any failure event) | — | depends on stage |

---

## 14. Complete Configuration Example

```yaml
experiment:
  id: "exp_3f7a8b2c1d4e"
  name: "abc-bottles-dit-xl-baseline"
  description: "ABC-DiT XL baseline on bottles-in-bin"
  version: "1.0.0"
  created: "2026-06-29T10:00:00Z"

dataset:
  id: "ds_8c2d4f6a1b3e"
  plugin: abc
  name: bottles_in_bin
  version: latest
  format: mcap
  splits: [train, val]
  cache_dir: ./cache

model:
  id: "mdl_2e7f3a9c5d1b"
  plugin: abc
  architecture: dit-xl
  checkpoint: null
  config:
    hidden_size: 1536
    depth: 32
    num_heads: 24
    state_dim: 14
    action_dim: 14
    chunk_length: 30

environment:
  id: "env_9a1b3c5d7e2f"
  type: sim
  simulator: mujoco
  robot:
    name: yam
    dof: 14
    gripper: parallel_jaw
  cameras:
    - { name: top, width: 224, height: 224, fps: 30 }
    - { name: left_wrist, width: 224, height: 224, fps: 30 }
    - { name: right_wrist, width: 224, height: 224, fps: 30 }

trainer:
  id: "trn_5b7d9f1a3c5e"
  plugin: abc
  batch_size: 90
  steps: 75000
  learning_rate: 1.0e-4
  gpus: 8
  mixed_precision: bf16
  optimizer:
    type: adamw
    beta1: 0.9
    beta2: 0.95
    weight_decay: 0.01
  scheduler:
    type: linear_warmup
    warmup_steps: 1000

evaluation:
  id: "evl_3c5e7f9a1b2d"
  plugin: abc
  seed: 20260511
  save_video: true
  metrics: [success_rate, mean_bottles_in_bin]
  tasks:
    - id: "tsk_put_bottles_sim"
      name: put_bottles_sim
      type: sim
      num_episodes: 20
      timeout_per_episode: 120

analysis:
  id: "anl_7f1a3c5e9b2d"
  capability_schema: robotics
  dimensions:
    - { id: "cap_success", name: success_rate, label: "成功率", weight: 0.4,
        metrics: [met_success_rate] }
    - { id: "cap_speed", name: speed, label: "执行速度", weight: 0.2,
        metrics: [met_episode_duration] }
    - { id: "cap_precision", name: precision, label: "动作精度", weight: 0.2,
        metrics: [met_trajectory_smoothness] }
    - { id: "cap_robustness", name: robustness, label: "鲁棒性", weight: 0.2,
        metrics: [met_success_variance] }
  failure_taxonomy: robotics_default
  radar: true

artifacts:
  checkpoint: true
  videos: true
  metrics: true
  logs: true
  summary: true
  report: true
  analysis: true

metadata:
  id: "met_2d4f6a8b0c1e"
  tags: [bc, bimanual, manipulation, baseline]
  authors: [traceos-team]
  project: abc-bottles-baselines
```

---

> **References**: RFC-0002 (Plugin Interface), RFC-0003 (ABC Adapter), RFC-0004 (Artifact Format), RFC-0005 (Analysis Object)
