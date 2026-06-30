# TraceOS Plugin Interface + Adapter SDK v1.0

> **Sprint**: 0
> **RFC**: RFC-0002 (Plugin Interface + Adapter SDK)
> **References**: RFC-0001 (Experiment Specification)

---

## 1. Architecture

```
┌──────────────────────────────────────────────────────────┐
│                    Adapter SDK (Public)                   │
│  traceos/adapter_sdk/base.py                              │
│  DatasetAdapter / ModelAdapter / TrainerAdapter /         │
│  EvaluatorAdapter / Analyzer                              │
│                                                          │
│  ← Community contributors implement these                 │
├──────────────────────────────────────────────────────────┤
│                    Plugins (Internal)                     │
│  traceos/plugins/base.py                                  │
│  Internal wrappers that adapt SDK → Engine                │
│                                                          │
│  traceos/plugins/abc/   ← Reference Implementation       │
│  traceos/plugins/mock/  ← Semantic Baseline              │
└──────────────────────────────────────────────────────────┘
```

| Layer | Audience | Purpose |
|-------|----------|---------|
| Adapter SDK | Community contributors | Write a new adapter by implementing ABCs |
| Plugins | TraceOS team | Internal adapter implementations |

---

## 2. Adapter SDK Interfaces (RFC-0002)

### DatasetAdapter

```python
class DatasetAdapter(ABC):
    """Implement this to add a new dataset source."""

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        """Unique adapter identifier, e.g. 'abc', 'lerobot', 'openx'"""
        ...

    @abstractmethod
    def download(self, spec: DatasetSpec) -> Path:
        """Download dataset. Return path to prepared data."""
        ...

    @abstractmethod
    def info(self, spec: DatasetSpec) -> dict:
        """Return dataset metadata: {name, episodes, size_gb, format, ...}"""
        ...

    @abstractmethod
    def validate(self, spec: DatasetSpec) -> list[str]:
        """Validate spec. Return list of errors (empty = valid)."""
        ...
```

### TrainerAdapter

```python
class TrainerAdapter(ABC):
    """Implement this to add a new training framework."""

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        ...

    @abstractmethod
    def train(
        self,
        experiment_spec: ExperimentSpec,
        run: Run,
        artifacts_dir: Path
    ) -> int:
        """
        Execute training. Return exit_code (0 = success).
        MUST NOT modify upstream algorithm code.
        """
        ...

    @abstractmethod
    def validate(self, spec: TrainerSpec) -> list[str]:
        ...
```

### EvaluatorAdapter

```python
class EvaluatorAdapter(ABC):
    """Implement this to add a new evaluation method."""

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        ...

    @abstractmethod
    def evaluate(
        self,
        run: Run,
        spec: EvaluationSpec,
        artifacts_dir: Path
    ) -> EvaluationResult:
        """Execute evaluation. Return standardized EvaluationResult."""
        ...

    @abstractmethod
    def validate(self, spec: EvaluationSpec) -> list[str]:
        ...
```

### Analyzer

```python
class Analyzer(ABC):
    """Implement this to add a new analysis dimension."""

    @property
    @abstractmethod
    def analyzer_id(self) -> str:
        ...

    @abstractmethod
    def analyze(self, run: Run) -> dict:
        """Analyze a run. Return analysis sub-object."""
        ...

    @abstractmethod
    def validate_schema(self, capability_schema: str) -> bool:
        """Can this analyzer handle this capability schema?"""
        ...
```

---

## 3. ABC Adapter Design (Reference Implementation)

ABC is the **first and reference** adapter. It proves the Adapter SDK is correct.

### ABCDataset

```python
class ABCDataset(DatasetAdapter):
    adapter_id = "abc"

    def download(self, spec) -> Path:
        # Calls: uv run prepare.py --full (for bottles task)
        # Or:    uv run export_hf_task.py --task <spec.name>
        pass

    def info(self, spec) -> dict:
        # Returns: {task_name, num_episodes, size_gb, format: "mcap"}
        pass
```

### ABCTrainer

```python
class ABCTrainer(TrainerAdapter):
    adapter_id = "abc"

    def train(self, experiment_spec, run, artifacts_dir) -> int:
        # 1. ParamMap: ExperimentSpec → ABC CLI args
        # 2. Build: uv run torchrun --standalone --nproc-per-node N train.py [args]
        # 3. subprocess.run, stdout → artifacts_dir/stdout.log
        # 4. Return exit_code
        # Does NOT modify abc_minimal/ or train.py
        pass
```

### ABCEvaluator

```python
class ABCEvaluator(EvaluatorAdapter):
    adapter_id = "abc"

    def evaluate(self, run, spec, artifacts_dir) -> EvaluationResult:
        # 1. Call eval_policy.py via subprocess
        # 2. Parse outputs/sim_eval_put_bottles/summary.json
        # 3. Convert to standardized EvaluationResult
        pass
```

### ParamMap (Critical)

```python
# traceos/plugins/abc/param_map.py
ABC_CLI_MAP = {
    "training.batch_size":       "--batch-size",
    "training.steps":            "--train-steps",
    "training.learning_rate":    "--optim.learning-rate",
    "training.gpus":             None,       # → --nproc-per-node
    "model.config.hidden_size":  "--model.hidden-size",
    "model.config.depth":        "--model.depth",
    "model.config.num_heads":    "--model.num-heads",
    "model.config.chunk_length": "--model.chunk-length",
    "evaluation.tasks[0].num_worlds": "--num-worlds",
}

# Constraints:
# - Explicit declaration (no auto-reflection)
# - None = requires special handling logic (must be documented)
# - Unmapped fields trigger warning during CLI generation
```

---

## 4. Mock Adapter Design (Semantic Baseline)

Mock Adapter is NOT a test tool. It is the **system semantic baseline** that verifies Adapter SDK correctness.

```yaml
# configs/mock_bottles.yaml
experiment:
  name: "mock-bottles-v1"
dataset:
  plugin: mock
  name: fake_bottles
  num_episodes: 5
model:
  plugin: mock
  architecture: fake_dit
trainer:
  plugin: mock
  fake_duration_seconds: 5
evaluation:
  plugin: mock
  fake_success_rate: 0.85
analysis:
  capability_schema: robotics
```

| Adapter | Mock Behavior | Code Budget |
|---------|--------------|-------------|
| MockDataset | Generate 5 fake episodes | ~30 lines |
| MockTrainer | sleep(5), create fake checkpoint | ~30 lines |
| MockEvaluator | Return deterministic EvaluationResult | ~30 lines |
| **Total** | | **≤ 150 lines** |

**Requirements**:
- Same Event types as ABC Adapter
- Same Artifact structure as ABC Adapter
- Deterministic (same input → same output)

---

## 5. Adapter Discovery

```python
# pyproject.toml
[project.entry-points."traceos.plugins"]
abc = "traceos.plugins.abc"
mock = "traceos.plugins.mock"
```

Adding a new adapter requires:
1. Implement `DatasetAdapter` / `TrainerAdapter` / `EvaluatorAdapter`
2. Register in `pyproject.toml` entry_points
3. **0 lines of Engine code modified**

---

## 6. Adapter Invariants (from SSGS v1.0)

| Invariant | Rule |
|-----------|------|
| **I1** | Adapter is Pure IO Layer — reads input, returns result, emits events |
| **I2** | ParamMap is Single Input Contract — deterministic, no implicit config |
| **I3** | Event Completeness — every key action produces an Event |
| **I4** | Mock Adapter = Reference Truth — same Events and Artifacts as ABC |
| **I5** | No Cross-Layer Leakage — Adapter does not affect Analysis/Report |

---

> **Next**: `docs/cli.md` — CLI Specification
