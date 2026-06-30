# TraceOS Architecture v1.0

> **Sprint**: 0
> **References**: RFC-0001 (Experiment Specification)

---

## 1. Repository Structure

```
traceos/
├── traceos/                          # Python package
│   ├── __init__.py                   # __version__ = "0.1.0"
│   ├── cli/                          # CLI layer (typer)
│   │   ├── __init__.py
│   │   ├── main.py                   # `experiment` entry point
│   │   ├── run.py                    # `experiment run`
│   │   ├── train.py                  # `experiment train`
│   │   ├── evaluate.py               # `experiment evaluate`
│   │   ├── report.py                 # `experiment report`
│   │   ├── analyze.py                # `experiment analyze`
│   │   ├── compare.py                # `experiment compare`
│   │   ├── datasets.py               # `experiment datasets *`
│   │   ├── runs.py                   # `experiment runs *`
│   │   ├── plugins.py                # `experiment plugins *`
│   │   └── config_cmd.py             # `experiment config *`
│   ├── core/                         # Domain models + registry + events
│   │   ├── __init__.py
│   │   ├── domain.py                 # All dataclasses (reference RFC-0001)
│   │   ├── spec.py                   # YAML → ExperimentSpec parser + validator
│   │   ├── registry.py              # RunRegistry (JSON file)
│   │   ├── events.py                # Event types + EventStore
│   │   └── errors.py                # Unified error types
│   ├── adapter_sdk/                  # External Adapter SDK (community interface)
│   │   ├── __init__.py
│   │   ├── base.py                   # DatasetAdapter, ModelAdapter, TrainerAdapter, EvaluatorAdapter, Analyzer
│   │   ├── helpers.py                # Validation, logging, path utilities
│   │   └── templates/               # Scaffold templates
│   │       ├── dataset_adapter.py.tmpl
│   │       ├── model_adapter.py.tmpl
│   │       └── evaluator_adapter.py.tmpl
│   ├── plugins/                      # Adapter implementations
│   │   ├── __init__.py
│   │   ├── base.py                   # Internal Plugin ABCs
│   │   ├── discovery.py              # Plugin auto-discovery (entry_points)
│   │   ├── abc/                      # ABC Adapter (first adapter)
│   │   │   ├── __init__.py
│   │   │   ├── dataset.py            # ABCDataset
│   │   │   ├── trainer.py            # ABCTrainer
│   │   │   ├── evaluator.py          # ABCEvaluator
│   │   │   ├── param_map.py          # Explicit ParamMap
│   │   │   └── config.yaml           # ABC defaults
│   │   └── mock/                     # Mock Adapter (semantic baseline)
│   │       ├── __init__.py
│   │       ├── dataset.py
│   │       ├── trainer.py
│   │       └── evaluator.py
│   ├── artifacts/                    # Unified output
│   │   ├── __init__.py
│   │   ├── layout.py                 # Standard directory structure
│   │   └── index.py                  # artifacts.json read/write
│   ├── reporters/                    # Report generation
│   │   ├── __init__.py
│   │   ├── html_reporter.py          # Jinja2 → HTML
│   │   └── json_reporter.py          # summary.json
│   └── analytics/                    # Analytics Engine
│       ├── __init__.py
│       ├── engine.py                 # AnalysisEngine
│       ├── base.py                   # Analyzer ABC
│       ├── capability/
│       │   ├── base.py
│       │   └── robotics.py
│       ├── failure/
│       │   ├── base.py
│       │   └── robotics.py
│       ├── compare/
│       │   └── base.py
│       ├── trend/
│       │   └── base.py
│       └── recommendation/
│           └── base.py
├── configs/                          # Example experiment configs
│   ├── bottle.yaml                   # Golden Demo
│   └── mock_bottles.yaml             # Mock Adapter config
├── examples/                         # Usage examples
│   ├── 01_hello_experiment.py
│   ├── 02_run_with_config.py
│   ├── 03_analyze_run.py
│   └── 04_compare_runs.py
├── tests/
│   ├── test_cli/
│   ├── test_core/
│   ├── test_plugins/
│   ├── test_reporters/
│   └── test_analytics/
├── docs/
│   ├── architecture.md               # This file
│   ├── domain.md
│   ├── plugin.md
│   ├── cli.md
│   ├── config.md
│   ├── experiment-specification.md   # RFC-0001
│   ├── gates/
│   │   ├── gate-0-signoff.md
│   │   └── sprint-2-ssgs.md
│   └── acceptance/
│       ├── final-acceptance.md
│       └── capability-coverage-map.md
├── pyproject.toml
└── README.md
```

---

## 2. Module Responsibilities

| Module | Responsibility | Depends On |
|--------|---------------|------------|
| `traceos/cli/` | User-facing CLI, command dispatch | core, plugins |
| `traceos/core/` | Domain models, spec parsing, registry, events | RFC-0001 |
| `traceos/adapter_sdk/` | External interface definitions (ABCs) | RFC-0001 |
| `traceos/plugins/` | Adapter implementations (ABC, Mock) | adapter_sdk, core |
| `traceos/artifacts/` | Output directory structure, artifact indexing | core |
| `traceos/reporters/` | HTML/JSON report generation | artifacts, analytics |
| `traceos/analytics/` | Analysis Engine (capability, failure, compare, trend, recommendation) | artifacts |

---

## 3. Data Flow

```
experiment run bottle.yaml
        │
        ▼
    CLI (main.py)
        │  parse YAML → ExperimentSpec (RFC-0001)
        ▼
    Runner (run.py)
        │  resolve plugin → create Run → emit RunCreated
        ├─► Dataset adapter  → download → emit DatasetPrepared
        ├─► Trainer adapter  → train → emit TrainingCompleted + CheckpointSaved*
        ├─► Evaluator adapter → eval → emit EvaluationCompleted → write summary.json
        ├─► Reporter          → generate report.html
        └─► Analytics Engine  → generate analysis.json → emit AnalysisCompleted
                │
                ▼
    outputs/<run-id>/       ← Standard Artifact layout (RFC-0004)
```

---

## 4. Event-Driven Architecture

All state changes are Events. Consumers (CLI, Dashboard, Agent) read Event Stream, not Python objects.

```
Event Flow:
  Runner ──emit──→ EventStore ──consume──→ Reporter
                    │                      └→ Dashboard (future)
                    └──────────────────────→ Agent (future)
```

**Emitter assignment** (clarified per Gate 0 review):
- **Runner/CLI**: lifecycle events (RunCreated, RunCompleted, RunFailed)
- **Adapter**: domain events (TrainingStarted, CheckpointSaved, EvaluationCompleted)
- **Reporter**: ReportGenerated
- **Analytics Engine**: AnalysisCompleted

---

## 5. Technology Choices

| Component | Choice | Rationale |
|-----------|--------|-----------|
| CLI framework | typer | Same ecosystem as ABC (tyro); rich help output |
| Config validation | pydantic v2 | Dataclass + runtime validation |
| HTML reports | Jinja2 | Lightweight, no server required |
| Charts | matplotlib + altair | Static + interactive |
| Registry | JSON file | Zero dependency, easy migration |
| Testing | pytest | Standard |
| Package management | uv + pyproject.toml | Same as ABC |
| Python | >= 3.10 | Dataclass support |

---

## 6. Design Principles

1. **Architecture First, Implementation Second, Optimization Last** — Prime Directive
2. **Event-Driven** — All state changes are Events; no direct Python object reads across layers
3. **ID-Everything** — All entities have UUID7; no name-based lookup
4. **Capability-Abstract** — Capability model is domain-agnostic; domain knowledge in Schema YAML
5. **Adapter-First** — Community contributes via Adapter SDK; Engine code unchanged
6. **Stage-Gated** — Every Sprint ends with Gate Review; no skipping
7. **Reference Implementation** — One adapter (ABC) proves the interface; Platform comes later
8. **SSOT** — RFC-0001 is the single source of truth; all modules reference it

---

> **Next**: `docs/domain.md` — Detailed domain model
