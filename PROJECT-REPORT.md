# TraceOS — Project Report v0.1.0

**2026-07-02**

---

## 1. Project Identity

| Field | Value |
|-------|-------|
| **Name** | TraceOS |
| **Tagline** | The Operating System for AI Experiments |
| **One-liner** | Turn every AI experiment into a standardized asset — comparable, versionable, reproducible, and analyzable |
| **Repository** | `https://github.com/grcasi/traceos` |
| **Version** | 0.1.0 |
| **License** | Apache 2.0 |
| **Language** | Python 3.10+ |
| **Tests** | 97 passing, 0 failing |
| **Lines of Code** | 3,671 (84 files) |
| **Sprints Completed** | 6 (Sprint 0 through Sprint 5) |
| **Stage Gates Passed** | 6 |

---

## 2. Problem Statement

Today, running an AI experiment means:

- Running a training script
- Running a separate evaluation script
- Finding outputs scattered across directories
- Manually comparing results
- Having no structured record of what happened

**Researchers spend more time managing experiments than learning from them.**

---

## 3. What TraceOS Does

TraceOS standardizes the entire experiment lifecycle:

```
Before:  prepare → train → eval → find summary.json → manually compare
After:   experiment run bottle.yaml → report.html + analysis.json + events.jsonl
```

One command. Standardized output. Every run tracked.

---

## 4. Architecture Overview

### 4.1 Five-Layer Stack

```
┌─────────────────────────────────────────┐
│  CLI Layer           experiment <cmd>   │
├─────────────────────────────────────────┤
│  Plugin Layer        ABC / Mock / Dummy │
├─────────────────────────────────────────┤
│  Adapter SDK         Public Interfaces  │
├─────────────────────────────────────────┤
│  Core                Spec / Domain /    │
│                      Events / Registry  │
├─────────────────────────────────────────┤
│  Analytics Engine    Capability /       │
│                      Failure / Compare  │
└─────────────────────────────────────────┘
```

### 4.2 Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Adapter communication | subprocess | Proves zero code modification of upstream |
| Plugin discovery | hardcoded dispatch (v0.1) | Simplicity; entry_points planned for v0.2 |
| Event persistence | JSONL append | Zero-dependency, human-readable, replayable |
| Report format | Self-contained HTML | No server, no framework, offline-capable |
| SSOT | RFC-0001 Experiment Spec | All modules reference a single definition |
| Parameter mapping | Explicit ParamMap | Deterministic, auditable, no auto-reflection |
| Capability model | Abstract (domain-agnostic) | Schema swap enables robotics→agent without Engine changes |

### 4.3 Repository Structure

```
traceos/
├── traceos/                # Python package (84 files)
│   ├── cli/                # 10 commands (typer)
│   ├── core/               # Domain, Events, Registry, Spec parser
│   ├── adapter_sdk/        # Public ABCs for contributors
│   ├── plugins/            # abc/, mock/ adapters
│   ├── artifacts/          # Standard directory layout
│   ├── reporters/          # HTML + JSON report generation
│   └── analytics/          # Engine + analyzers
├── configs/                # bottle.yaml, mock_bottles.yaml, dummy.yaml
├── examples/               # 01_hello, 02_run, dummy_adapter/
├── tests/                  # 97 tests across 7 modules
├── docs/                   # 15 architecture documents
├── CHANGELOG.md
├── PROJECT-REPORT.md
└── README.md
```

---

## 5. Core Concepts

### 5.1 Experiment Specification (RFC-0001)

The single source of truth. Every component references this specification.

9 spec objects: DatasetSpec, ModelSpec, EnvironmentSpec, TrainerSpec, EvaluationSpec, AnalysisSpec, ArtifactSpec, MetadataSpec — plus top-level ExperimentSpec.

### 5.2 ID System

All entities carry UUID7 with type prefixes: `exp_`, `run_`, `ds_`, `mdl_`, `evt_`, `art_`, `rpt_`, `anl_`. No name-based lookup.

### 5.3 Event-Driven

18 event types cover the complete lifecycle. EventStore appends JSONL — human-readable, replayable, no external dependency. Events are the audit trail.

### 5.4 System Stability Gate (SSGS)

Five invariants that, if broken, invalidate the architecture:

| Invariant | Rule |
|-----------|------|
| I1 | Adapter is Pure IO Layer |
| I2 | ParamMap is Single Input Contract |
| I3 | Event Completeness |
| I4 | Mock Adapter = Reference Truth |
| I5 | No Cross-Layer Leakage |

### 5.5 Stage-Gated Development

Code cannot flow continuously. Every Sprint ends with a formal Gate Review requiring sign-off. 6 Gates from Architecture through Analysis.

---

## 6. Module Details

### 6.1 CLI — 10 Commands

| Command | Input | Output |
|---------|-------|--------|
| `experiment run` | YAML config | report.html + analysis.json + events.jsonl |
| `experiment train` | YAML config | checkpoint + metrics |
| `experiment evaluate` | run-id | summary.json + videos |
| `experiment report` | run-id | report.html (--format json) |
| `experiment analyze` | run-id | analysis.json |
| `experiment compare` | run-id-1 run-id-2 | comparison.json |
| `experiment datasets` | — | sub-commands |
| `experiment runs` | — | list/info/delete/clean |
| `experiment plugins` | — | list/info/validate |
| `experiment config` | — | show/init/validate |

### 6.2 Adapters

| Adapter | GPU Required | Lines | Use Case |
|---------|-------------|-------|----------|
| **mock** | No | 87 | Instant demo with deterministic fake data |
| **abc** | Yes (8x GPU) | ~200 | Full ABC-130K DiT training pipeline |
| **dummy** | No | 45 | Minimal example proving SDK independence |

### 6.3 Analytics Engine

Plugin-based. Five analyzer types orchestrated by AnalysisEngine:

- **CapabilityAnalyzer** — Robotics: success rate, precision, speed, robustness (domain-agnostic base: agent/ocr/llm/audio schemas ready)
- **FailureAnalyzer** — Automatic classification into grasp failure / placement miss / timeout
- **ComparisonAnalyzer** — Dimension-by-dimension delta with winner detection
- **TrendAnalyzer** — Metric evolution across multiple runs
- **RecommendationAnalyzer** — Prioritized, evidence-backed improvement suggestions

### 6.4 Reports

- **HTML Report** — Self-contained, opens offline, no React/Next.js. Sections: summary cards, event timeline, episode details, config snapshot
- **JSON Report** — Structured: summary, evaluation, events, artifacts, config

### 6.5 Event System

17 events per run covering the full lifecycle:
```
experiment.created → dataset.download.* → training.* → evaluation.* → report.generated → analysis.completed → run.completed
```

### 6.6 Run Registry

`outputs/index.json` — queryable catalog. Filter by status, plugin, date. Clean old runs with `experiment runs clean --before <date>`.

---

## 7. Acceptance Verification

All five Final Acceptance Tests pass:

| Test | Criteria | Result |
|------|----------|--------|
| AT-1 | One-command to report.html | PASS |
| AT-2 | Zero modification of ABC code | PASS |
| AT-3 | Second adapter via SDK | PASS (Mock + Dummy) |
| AT-4 | AnalysisObject > ABC summary.json | PASS (6 vs 2 dimensions) |
| AT-5 | 30-minute portability | PASS (~5 min fresh install) |

---

## 8. Development Process

### 8.1 Sprint History

| Sprint | Name | Tests | Key Deliverable |
|--------|------|-------|-----------------|
| **0** | Architecture | — | 6 architecture docs, RFC-0001 |
| **1** | CLI + SDK Skeleton | 39 | `experiment --help` fully functional |
| **2** | System Stability Gate | 57 | ABC + Mock adapters, ParamMap, 5 invariants |
| **3** | Artifact & Registry | 75 | Standard outputs, RunRegistry, events.jsonl |
| **4** | Report Pipeline | 84 | HTML/JSON Trace Report |
| **5** | Analytics Engine | 97 | AnalysisObject, 5 analyzers |

### 8.2 Quality Gates

```
Gate 0 → Architecture Review      → APPROVED (0 critical issues)
Gate 1 → API Review              → PASS
Gate 2 → System Stability Gate   → 5/5 invariants PASS
Gate 3 → Data Review             → PASS
Gate 4 → UX Review               → PASS
Gate 5 → Analysis Review         → PASS
```

### 8.3 Methodology

- **SOP-bound**: all decisions follow [SOP-001](D:\Brain\SOP\SOP-001-AI项目立项标准化流程.md)
- **Stage-gated**: no Sprint proceeds without formal Gate sign-off
- **Test-first**: each Sprint has DoD with explicit test count thresholds
- **RFC-driven**: 5 RFCs form the specification backbone
- **Golden Demo**: `experiment run configs/mock_bottles.yaml` must always work

---

## 9. Validation (Milestone M1)

### 9.1 Cold-start Test

Mock new developer: 6 friction points identified, README fixed. Quick Start now works from `git clone` to `report.html` in under 5 minutes.

### 9.2 A/B Comparison

10-capability comparison matrix shows TraceOS adds 9 capabilities beyond raw ABC: standardized artifacts, registry, events, analysis, failure taxonomy, recommendations, comparison, HTML report, plugin interface.

### 9.3 SDK Independence

Dummy adapter built in 15 minutes — 45 lines, 0 Adapter SDK changes, 3 Engine registration lines. Proves the SDK is not ABC-bound.

### 9.4 User Validation

Test kit prepared (`docs/validation/user-test-kit.md`). Awaiting real user for Exit 3.

---

## 10. Current Limitations

| Limitation | Planned Fix |
|------------|-------------|
| ABC Adapter requires GPU | v0.2 cloud runner abstraction |
| Plugin discovery hardcoded | v0.2 entry_points-based |
| Failure classification heuristic | v0.2 trajectory-based analysis |
| Robotics-only capability schema | v0.2 agent/ocr/llm/audio schemas |
| Windows Unicode display issues | v0.2 encoding fixes |
| Commands require project root | v0.2 path resolution |

---

## 11. v0.2 Roadmap

| Priority | Item |
|----------|------|
| P0 | entry_points plugin discovery |
| P0 | Cloud runner (decouple from local GPU) |
| P1 | OpenVLA or ACT adapter |
| P1 | Improved failure analysis accuracy |
| P2 | Multi-domain capability schemas |
| P2 | `experiment init` project scaffolding |
| P3 | Dashboard (React) — only after Analysis Engine is stable |

---

## 12. Key Metrics

```
Python files:        84
Lines of code:       3,671
Tests:               97 passed, 0 failed
Documentation:       15 docs, 5 RFCs
Adapters:            3 (Mock, ABC, Dummy)
CLI commands:        10
Event types:         18
Events per run:      17
Config presets:      3
Output artifacts:    9 per run
Stage gates:         6 (all passed)
Sprints:             6 (all complete)
```

---

## 13. Acknowledgments

TraceOS was inspired by and initially built as an experiment management wrapper for the **ABC-130K** project.

### Upstream Project

| Item | Detail |
|------|--------|
| **Paper** | [Scalable Behavior Cloning with Open Data, Training, and Evaluation](https://export.arxiv.org/abs/2606.27375) |
| **arXiv ID** | 2606.27375 (June 2026) |
| **Authors** | Arthur Allshire, Himanshu Gaurav Singh, Ritvik Singh, Adam Rashid, Hongsuk Choi, David McAllister, Justin Yu, Yiyuan Chen, Huang Huang, Pieter Abbeel, Xi Chen, Rocky Duan, Phillip Isola, Jitendra Malik, Fred Shentu, Guanya Shi, Philipp Wu, Angjoo Kanazawa |
| **Repository** | [amazon-far/abc](https://github.com/amazon-far/abc) (Apache 2.0) |
| **Dataset** | [XDOF/ABC-130k](https://huggingface.co/datasets/XDOF/ABC-130k) — 3,555 hours, 130K+ episodes, 195 tasks |

### Relationship

- The **ABC Adapter** in TraceOS wraps the original ABC training/evaluation scripts via `subprocess`
- **Zero lines** of ABC source code are modified (verified by `git diff`)
- ABC's DiT model, DINOv3 vision backbone, CLIP text encoder, and MuJoCo simulation are used as-is
- The Mock Adapter and Dummy Adapter are independent of ABC — they exist solely to validate the Adapter SDK

### Third-Party Components

| Component | License | Source |
|-----------|---------|--------|
| DINOv3 (ViT-B/16) | Meta DINOv3 License | [facebookresearch/dinov3](https://github.com/facebookresearch/dinov3) |
| OpenAI CLIP (ViT-B/32) | MIT | [openai/CLIP](https://github.com/openai/CLIP) |
| i2rt YAM (MuJoCo model) | MIT | [i2rt-robotics](https://github.com/i2rt-robotics) |

TraceOS is not affiliated with the ABC authors, Amazon, Meta, or OpenAI.

---

## 14. Project Links

| Resource | Path |
|----------|------|
| README | [README.md](README.md) |
| Changelog | [CHANGELOG.md](CHANGELOG.md) |
| Experiment Spec (RFC-0001) | [docs/experiment-specification.md](docs/experiment-specification.md) |
| Architecture | [docs/architecture.md](docs/architecture.md) |
| Domain Model | [docs/domain.md](docs/domain.md) |
| Plugin Interface | [docs/plugin.md](docs/plugin.md) |
| CLI Spec | [docs/cli.md](docs/cli.md) |
| Config Spec | [docs/config.md](docs/config.md) |
| Gate 0 Sign-off | [docs/gates/gate-0-signoff.md](docs/gates/gate-0-signoff.md) |
| SSGS v1.0 | [docs/gates/sprint-2-ssgs.md](docs/gates/sprint-2-ssgs.md) |
| Final Acceptance | [docs/acceptance/final-acceptance.md](docs/acceptance/final-acceptance.md) |
| Capability Coverage | [docs/acceptance/capability-coverage-map.md](docs/acceptance/capability-coverage-map.md) |
| Release Notes | [docs/release/v0.1.0.md](docs/release/v0.1.0.md) |
| User Test Kit | [docs/validation/user-test-kit.md](docs/validation/user-test-kit.md) |
