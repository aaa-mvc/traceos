# TraceOS Domain Model v1.0

> **Sprint**: 0
> **References**: RFC-0001 (Experiment Specification)

---

## 1. Entity Relationship Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                      ExperimentSpec                          │
│  (YAML → Python dataclass, immutable definition)             │
│  id, name, description, version, created                     │
│  dataset: DatasetSpec    model: ModelSpec                    │
│  environment: EnvironmentSpec   trainer: TrainerSpec         │
│  evaluation: EvaluationSpec     analysis: AnalysisSpec       │
│  artifacts: ArtifactSpec        metadata: MetadataSpec       │
└────────────┬─────────────────────────────────────────────────┘
             │ 1:N (one experiment, many runs)
             ▼
┌──────────────────────────────────────────────────────────────┐
│                           Run                                │
│  (One execution of an Experiment, stateful lifecycle)        │
│  run_id: str (UUID7)       experiment_id: str (FK)           │
│  status: RunStatus         started_at / finished_at          │
│  artifacts: ArtifactSet    evaluation: EvaluationResult?     │
│  analysis: AnalysisObject? error: str?                       │
└────────────┬─────────────────────────────────────────────────┘
             │ 1:1
             ▼
┌──────────────────────────────────────────────────────────────┐
│                       ArtifactSet                            │
│  (All outputs of one Run)                                     │
│  run_dir: Path          outputs/<run-id>/                    │
│  config_snapshot: Path  checkpoint: Path?                    │
│  videos: list[Path]     metrics: Path?                       │
│  stdout_log: Path       summary: Path?                       │
│  report: Path?          analysis: Path?                      │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                     EvaluationResult                         │
│  run_id: str           task_name: str                        │
│  success_rate: float   num_episodes: int                     │
│  num_success: int      per_episode: list[EpisodeResult]      │
│  metrics: dict[str, float]   video_paths: list[Path]         │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                     AnalysisObject (★ Core Innovation)        │
│  analysis_id: str      run_id: str                           │
│  capability: dict[str, CapabilityScore]                      │
│  failure: FailureTaxonomy                                    │
│  comparison: ComparisonData?                                 │
│  trend: TrendData?                                           │
│  recommendations: list[Recommendation]                       │
│  generated_at: str                                           │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│              Capability Abstract Model (Cross-Domain)        │
│                                                              │
│  Capability  ←  Metric  ←  Score  ←  Evidence               │
│  (abstract)    (dimension) (value)  (raw data ref)           │
│                                                              │
│  Domain Schema (YAML) defines which Capabilities/Metrics     │
│  Engine code is invariant                                    │
└──────────────────────────────────────────────────────────────┘
```

---

## 2. Entity Lifecycle

```
                    ┌──────────────────────────────────┐
                    │          ExperimentSpec           │
                    │  (immutable after Gate 0 freeze)  │
                    └──────────────┬───────────────────┘
                                   │ 1:N
                                   ▼
    ┌──────────┐    ┌──────────┐    ┌──────────┐
    │  Run 1   │    │  Run 2   │    │  Run 3   │
    │ COMPLETED│    │ COMPLETED│    │  FAILED  │
    └────┬─────┘    └────┬─────┘    └────┬─────┘
         │               │               │
    ┌────▼─────┐    ┌────▼─────┐    ┌────▼─────┐
    │Artifact  │    │Artifact  │    │  Error   │
    │+ Eval    │    │+ Eval    │    │  Payload │
    │+ Analysis│    │+ Analysis│    └──────────┘
    └──────────┘    └──────────┘
```

### RunStatus State Machine

```
PENDING ──→ PREPARING ──→ TRAINING ──→ EVALUATING ──→ ANALYZING ──→ COMPLETED
   │            │             │              │              │
   └────────────┴─────────────┴──────────────┴──────────────┘
                              │
                           FAILED
```

| Status | Meaning | Next |
|--------|---------|------|
| PENDING | Run created, not started | PREPARING |
| PREPARING | Dataset downloading | TRAINING or FAILED |
| TRAINING | Model training in progress | EVALUATING or FAILED |
| EVALUATING | Policy evaluation | ANALYZING or FAILED |
| ANALYZING | Analysis generation | COMPLETED or FAILED |
| COMPLETED | Terminal success | — |
| FAILED | Terminal failure | — (recoverable stages can retry) |

---

## 3. Key Relationships

```
ExperimentSpec ──1:N──→ Run
Run ──1:1──→ ArtifactSet
Run ──1:1──→ EvaluationResult
Run ──1:1──→ AnalysisObject
Run ──1:N──→ Event

AnalysisObject ──references──→ EvaluationResult (input source)
AnalysisObject ──references──→ ArtifactSet (evidence location)
```

---

## 4. Complete Dataclass Definitions

See RFC-0001 for all Spec definitions. Key runtime objects:

```python
@dataclass
class Run:
    run_id: str               # UUID7
    experiment_id: str        # FK → ExperimentSpec.id
    status: RunStatus
    started_at: str           # ISO 8601
    finished_at: str | None
    artifacts: ArtifactSet | None
    evaluation: EvaluationResult | None
    analysis: AnalysisObject | None
    error: str | None

@dataclass
class ArtifactSet:
    run_dir: Path
    config_snapshot: Path     # frozen config.yaml copy
    checkpoint: Path | None
    videos: list[Path]
    metrics: Path | None      # metrics.jsonl
    stdout_log: Path
    stderr_log: Path
    summary: Path | None      # summary.json
    report: Path | None       # report.html
    analysis: Path | None     # analysis.json

@dataclass
class EvaluationResult:
    run_id: str
    task_name: str
    success_rate: float       # 0.0 ~ 1.0
    num_episodes: int
    num_success: int
    per_episode: list[EpisodeResult]
    metrics: dict[str, float]
    video_paths: list[Path]

@dataclass
class EpisodeResult:
    episode_id: int
    success: bool
    duration_s: float
    metrics: dict[str, float]

@dataclass
class AnalysisObject:
    analysis_id: str
    run_id: str
    experiment_id: str
    generated_at: str
    capability: dict[str, CapabilityScore]
    failure: FailureTaxonomy
    comparison: ComparisonData | None
    trend: TrendData | None
    recommendations: list[Recommendation]

@dataclass
class CapabilityScore:
    capability_id: str
    label: str
    value: float              # 0.0~1.0
    confidence: float
    evidence_count: int
    metrics: dict[str, float]

@dataclass
class FailureTaxonomy:
    schema: str
    total_failures: int
    categories: dict[str, int]
    per_episode: list[dict]

@dataclass
class ComparisonData:
    baseline_run_id: str
    dimensions: list[ComparisonDimension]

@dataclass
class ComparisonDimension:
    name: str
    baseline_value: float
    current_value: float
    delta: float
    delta_pct: float
    winner: str               # "baseline" | "current" | "tie"

@dataclass
class TrendData:
    runs: list[str]
    series: dict[str, list[float]]

@dataclass
class Recommendation:
    priority: str             # "high" | "medium" | "low"
    category: str
    description: str
    evidence: str
```

---

## 5. Cross-Reference Validation

Every field defined here MUST trace back to RFC-0001.

| Entity | RFC-0001 Section |
|--------|-----------------|
| ExperimentSpec | §1 |
| DatasetSpec | §2 |
| ModelSpec | §3 |
| EnvironmentSpec | §4 |
| TrainerSpec | §5 |
| EvaluationSpec | §6 |
| AnalysisSpec | §7 |
| ArtifactSpec | §8 |
| MetadataSpec | §9 |
| Event | §11 |
| Capability/Metric/Score/Evidence | §12 |

---

> **Next**: `docs/plugin.md` — Plugin Interface + Adapter SDK
