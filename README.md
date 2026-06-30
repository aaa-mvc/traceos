# TraceOS

**The Operating System for AI Experiments.**

Turn every Experiment into a Standardized Asset — comparable, versionable, shareable, reproducible, and analyzable by agents.

---

## Quick Start

```bash
# 1. Clone and install
git clone https://github.com/your-org/traceos.git
cd traceos
pip install -e .

# 2. Run your first experiment (no GPU needed)
experiment run configs/mock_bottles.yaml

# 3. Open the report
# → outputs/<run-id>/report.html
```

**Expected output in under 2 minutes**: an HTML report with success rate, event timeline, episode details, and a structured `analysis.json`.

---

## What You Get

| Command | What it does |
|---------|-------------|
| `experiment run <config>` | One command: train + evaluate + report + analyze |
| `experiment runs list` | See all your experiment history |
| `experiment compare <id1> <id2>` | Compare two runs side by side |
| `experiment report <run-id>` | Generate HTML/JSON report |
| `experiment analyze <run-id>` | Generate capability vector + failure taxonomy |

```bash
experiment --help   # See all 10 commands
```

---

## Golden Demo

The `configs/mock_bottles.yaml` demo runs entirely on CPU with fake data — **no GPU, no dataset download required**.

For the full demo with real ABC data (requires GPU + ABC repository):

```bash
# Requires: G:\github\abc-robotics cloned and set up with `uv sync`
experiment run configs/bottle.yaml
```

---

## Installation

**Prerequisites**: Python 3.10+, pip

```bash
git clone https://github.com/your-org/traceos.git
cd traceos
pip install -e .
```

Verify:

```bash
experiment --version   # → experiment v0.1.0
experiment --help      # → 10 commands
```

---

## Output Structure

Every run produces a standardized directory:

```
outputs/<run-id>/
├── experiment.json       # Frozen config snapshot
├── artifacts.json        # Output index
├── events.jsonl          # Full event timeline (17+ events)
├── report.html           # Self-contained HTML report
├── analysis.json         # Capability vector + failure taxonomy + recommendations
├── train/
│   ├── metrics.jsonl
│   ├── stdout.log
│   └── checkpoint/last.pt
└── eval/
    └── summary.json
```

---

## Modules

| Module | Purpose |
|--------|---------|
| **TraceOS** | Core CLI + SDK + Plugin System |
| **Trace Intelligence** | Analytics Engine — Capability Vector / Failure Taxonomy / Comparison |
| **CapTrace** | Robotics-specific Capability Analysis |
| **Trace Report** | HTML/JSON Report Generation |

---

## Architecture

TraceOS follows a Stage-Gated development process. Each Sprint ends with a formal Gate review.

| Document | Content |
|----------|---------|
| [Experiment Specification](docs/experiment-specification.md) | RFC-0001 — formal spec for all entities |
| [Architecture](docs/architecture.md) | Repository structure, data flow, tech choices |
| [Domain Model](docs/domain.md) | Entity relationships, lifecycle, state machine |
| [Plugin Interface](docs/plugin.md) | Adapter SDK, ABC/Mock/Dummy adapters |
| [CLI Spec](docs/cli.md) | All commands with inputs/outputs/error codes |
| [Config Spec](docs/config.md) | YAML schema with Golden Demo example |
| [Gate 0 Sign-off](docs/gates/gate-0-signoff.md) | Architecture review checklist |
| [SSGS v1.0](docs/gates/sprint-2-ssgs.md) | System Stability Gate Spec — the 5 invariants |
| [Final Acceptance](docs/acceptance/final-acceptance.md) | 5 acceptance tests with sign-off |
| [Capability Coverage](docs/acceptance/capability-coverage-map.md) | Architecture-to-acceptance mapping |

## RFCs

| RFC | Title | Status |
|-----|-------|--------|
| RFC-0001 | Experiment Specification | Accepted |
| RFC-0002 | Plugin Interface + Adapter SDK | Accepted |
| RFC-0003 | ABC Adapter | Accepted |
| RFC-0004 | Artifact Format | Accepted |
| RFC-0005 | Analysis Object | Accepted |

---

## Adapters

TraceOS ships with three adapters:

| Adapter | Config | Needs GPU? | Notes |
|---------|--------|-----------|-------|
| **mock** | `configs/mock_bottles.yaml` | No | Instant demo, fake data |
| **dummy** | `configs/dummy.yaml` | No | Minimal example for learning the SDK |
| **abc** | `configs/bottle.yaml` | Yes (8 GPUs) | Real ABC-130K dataset + DiT training |

To add your own adapter, implement 3 interfaces from `traceos/adapter_sdk/base.py`:
`DatasetAdapter`, `TrainerAdapter`, `EvaluatorAdapter`. See `examples/dummy_adapter/` for a minimal working example.

---

## Development

```bash
# Run tests
pytest tests/ -v

# Run a specific demo
experiment run configs/mock_bottles.yaml
experiment run configs/dummy.yaml

# Explore history
experiment runs list
experiment runs info <run-id>
experiment compare <run-id-1> <run-id-2>
```

---

## License

Apache 2.0
