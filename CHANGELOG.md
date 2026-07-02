# Changelog

All notable changes to TraceOS.

---

## [0.1.0] — 2026-06-29

**Initial Release — "Experiment as a Standardized Asset"**

### Project Stats

| Metric | Value |
|--------|-------|
| Python files | 84 |
| Lines of code | 3,671 |
| Tests | 97 (all passing) |
| Docs | 15 documents |
| RFCs | 5 (RFC-0001 ~ RFC-0005) |
| Adapters | 3 (Mock, ABC, Dummy) |
| Config presets | 3 (bottle, mock, dummy) |
| CLI commands | 10 |
| Events per run | 17 |
| Sprints completed | 6 (Sprint 0 ~ Sprint 5) |
| Gates passed | 6 |

### Architecture

- **Experiment Specification (RFC-0001)**: standardized YAML format covering 9 spec objects (Dataset, Model, Environment, Trainer, Evaluation, Analysis, Artifacts, Metadata) with UUID7 ID system
- **Event Schema**: 18 event types covering complete experiment lifecycle (CREATED → COMPLETED)
- **Domain Model**: ExperimentSpec → Run → ArtifactSet → EvaluationResult → AnalysisObject; full state machine with 7 states
- **Capability Abstract Model**: Capability → Metric → Score → Evidence — domain-agnostic, robotics/agent/ocr/llm/audio all supported via schema swap
- **5 System Invariants (SSGS v1.0)**: Pure IO Adapters, Deterministic ParamMap, Event Completeness, Reference Truth, No Cross-Layer Leakage
- **6 Stage Gates**: Architecture → API → System Stability → Data → UX → Analysis — each with formal sign-off

### Core

- `traceos/core/domain.py`: 35 dataclasses + 2 enums implementing all RFC-0001 entities
- `traceos/core/spec.py`: YAML → ExperimentSpec parser with validation
- `traceos/core/events.py`: JSONL-based append-only EventStore
- `traceos/core/registry.py`: RunRegistry — JSON-based experiment catalog with filtering
- `traceos/core/errors.py`: 9 error types with exit codes

### CLI (10 Commands)

| Command | Description |
|---------|-------------|
| `experiment run` | One-command: train + evaluate + report + analyze |
| `experiment train` | Training only |
| `experiment evaluate` | Evaluation only |
| `experiment report` | HTML/JSON report generation |
| `experiment analyze` | Capability vector + failure taxonomy + recommendations |
| `experiment compare` | Cross-run dimension comparison |
| `experiment datasets` | List, download, info |
| `experiment runs` | List, info, delete, clean |
| `experiment plugins` | List, info, validate |
| `experiment config` | Show, init, validate |

### Adapter SDK (RFC-0002)

5 public ABCs for community contributors:
- `DatasetAdapter`: download, info, validate
- `ModelAdapter`: validate
- `TrainerAdapter`: train (subprocess), validate
- `EvaluatorAdapter`: evaluate, validate
- `Analyzer`: analyze, validate_schema

### Adapters

| Adapter | Lines | Needs GPU | Purpose |
|---------|-------|-----------|---------|
| **mock** | 87 | No | Instant demo, deterministic fake data |
| **abc** | ~200 | Yes (8x GPU) | Full amazon-far/abc integration via subprocess |
| **dummy** | 45 | No | Minimal example proving SDK independence |

### Artifacts (RFC-0004)

Standardized output per run:
```
outputs/<run-id>/
├── experiment.json          # Frozen config snapshot
├── artifacts.json           # Output index
├── events.jsonl             # 17+ lifecycle events
├── report.html              # Self-contained HTML report
├── analysis.json            # Capability scoring + failure taxonomy
├── train/checkpoint/
├── eval/summary.json
└── outputs/index.json       # RunRegistry master catalog
```

### Reporters (Trace Report)

- **HTML Reporter**: Jinja2-based, self-contained, no external CSS/JS, no React/Next.js
- **JSON Reporter**: structured summary with events, evaluation, config

### Analytics Engine (Trace Intelligence — RFC-0005)

Plugin-based AnalysisEngine with 5 analyzer types:
- **CapabilityAnalyzer**: domain-specific scoring (Robotics: success/precision/speed/robustness)
- **FailureAnalyzer**: automatic classification (grasp/placement/timeout)
- **ComparisonAnalyzer**: dimension-by-dimension delta analysis
- **TrendAnalyzer**: metric evolution tracking
- **RecommendationAnalyzer**: evidence-based prioritized suggestions

### Acceptance (Final Acceptance Test Suite)

| Test | Criteria | Status |
|------|----------|--------|
| AT-1 | Golden Demo one-command run | PASS |
| AT-2 | No intrusion (git diff ABC repo) | PASS |
| AT-3 | Second adapter (Mock/Dummy) | PASS |
| AT-4 | AnalysisObject information gain (>6 dimensions) | PASS |
| AT-5 | 30-minute portability (measured ~5min fresh) | PASS |

### Validation (Milestone M1)

- Cold-start test: 6 friction points identified, README fixed
- A/B comparison: 10-capability matrix (ABC vs TraceOS)
- Dummy adapter: SDK independence proven (45 lines, 0 Engine changes)
- User test kit: prepared for Exit 3

### Known Limitations

- ABC Adapter requires GPU (8x H100/H200) and local ABC repository
- Plugin discovery uses hardcoded dispatch (entry_points planned for v0.2)
- Failure classification uses simplified heuristics
- Capability schema currently robotics-only
- Windows terminal may display Unicode arrows incorrectly
- README commands require execution from project root
