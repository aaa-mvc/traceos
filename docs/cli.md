# TraceOS CLI Specification v1.0

> **Sprint**: 0
> **References**: RFC-0001 (Experiment Specification)

---

## 1. Command Hierarchy

```
experiment
│
├── run <config.yaml> [options]          One-command: train + eval + report + analyze
├── train <config.yaml> [options]        Training only
├── evaluate <run-id> [options]          Evaluation only
├── report <run-id> [options]            Report generation
├── analyze <run-id> [options]           Analysis generation
├── compare <id1> <id2> [options]        Cross-experiment comparison
│
├── datasets list [--plugin <name>]      List available datasets
├── datasets download <name> [options]    Download a dataset
├── datasets info <name>                 Show dataset details
│
├── runs list [options]                  List all runs
├── runs info <run-id> [--json]          Show run details
├── runs delete <run-id> [--force]       Delete a run
├── runs clean [options]                 Clean old runs
│
├── plugins list                         List installed plugins
├── plugins info <name>                  Show plugin details
├── plugins validate <name>              Validate a plugin
│
└── config show [--path]                 Show current config
    config init [--dir <path>]           Initialize project config
    config validate <config.yaml>        Validate a config file
```

---

## 2. Command Reference

### 2.1 `experiment run`

**One command to rule them all.**

```
experiment run <config.yaml>
    [--name <name>]              Override experiment name
    [--no-train]                 Skip training (use existing checkpoint)
    [--no-eval]                  Skip evaluation
    [--no-report]                Skip report generation
    [--no-analyze]               Skip analysis
    [--output-dir <path>]        Override output directory
```

| Field | Value |
|-------|-------|
| Input | `config.yaml` (RFC-0001 compliant) |
| Output | `outputs/<run-id>/` with complete ArtifactSet |
| Exit 0 | Run completed successfully |
| Exit 1 | Training failed |
| Exit 2 | Evaluation failed |
| Exit 3 | Config invalid |
| Exit 4 | Analysis failed |

---

### 2.2 `experiment train`

```
experiment train <config.yaml>
    [--resume <run-id>]          Resume from checkpoint
    [--dry-run]                  Validate only, don't execute
```

| Field | Value |
|-------|-------|
| Input | `config.yaml` |
| Output | checkpoint.pt, metrics.jsonl, stdout.log |
| Exit 0 | Training completed |
| Exit 1 | Training failed |
| Exit 3 | Config invalid |

---

### 2.3 `experiment evaluate`

```
experiment evaluate <run-id>
    [--task <task>]              Override eval task
    [--num-worlds <n>]           Override num episodes
    [--no-video]                 Skip video recording
```

| Field | Value |
|-------|-------|
| Input | `run-id` (must have checkpoint) |
| Output | summary.json, videos/*.mp4 |
| Exit 0 | Evaluation completed |
| Exit 1 | No checkpoint found |
| Exit 2 | Evaluation failed |

---

### 2.4 `experiment report`

```
experiment report <run-id>
    [--format html|json]         Output format (default: html)
    [--output <path>]            Custom output path
```

| Field | Value |
|-------|-------|
| Input | `run-id` (must have evaluation result) |
| Output | report.html or summary.json |
| Exit 0 | Report generated |
| Exit 1 | No evaluation result found |

---

### 2.5 `experiment analyze`

```
experiment analyze <run-id>
    [--schema <name>]            Capability schema (default: from config)
    [--baseline <run-id>]        Comparison baseline
    [--output <path>]            Custom output path
```

| Field | Value |
|-------|-------|
| Input | `run-id` (must have evaluation result) |
| Output | analysis.json |
| Exit 0 | Analysis completed |
| Exit 1 | No evaluation result found |
| Exit 2 | Schema not supported |

---

### 2.6 `experiment compare`

```
experiment compare <run-id-1> <run-id-2>
    [--dimensions <list>]        Dimensions to compare
    [--output <path>]            Custom output path
```

| Field | Value |
|-------|-------|
| Input | Two `run-id`s |
| Output | comparison.json |
| Exit 0 | Comparison generated |
| Exit 1 | One or both runs not found |

---

### 2.7 `experiment datasets`

```
experiment datasets list
    [--plugin <name>]            Filter by plugin

experiment datasets download <name>
    [--plugin <name>]            Plugin to use
    [--split <split>]            train | val | all

experiment datasets info <name>
    [--json]                     Machine-readable output
```

---

### 2.8 `experiment runs`

```
experiment runs list
    [--limit <n>]                Max runs (default: 50)
    [--status <status>]          Filter by status
    [--plugin <name>]            Filter by plugin
    [--json]                     Machine-readable

experiment runs info <run-id>
    [--json]                     Machine-readable

experiment runs delete <run-id>
    [--force]                    Skip confirmation

experiment runs clean
    [--before <date>]            Delete runs before date
    [--dry-run]                  List what would be deleted
```

---

### 2.9 `experiment plugins`

```
experiment plugins list          List all installed plugins

experiment plugins info <name>   Show plugin adapter IDs and status

experiment plugins validate <name>
    Run adapter.validate() for all adapters in plugin
```

---

### 2.10 `experiment config`

```
experiment config show
    [--path]                     Show config file path only

experiment config init
    [--dir <path>]               Initialize project directory

experiment config validate <config.yaml>
    Validate YAML against RFC-0001 schema
```

---

## 3. Global Options

```
experiment [GLOBAL OPTIONS] <command>

--help, -h          Show help
--version, -V       Show version
--verbose, -v        Increase log verbosity (-v, -vv, -vvv)
--quiet, -q          Suppress non-error output
--cache-dir <path>   Override ABC_CACHE
```

---

## 4. Error Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Training failed |
| 2 | Evaluation failed |
| 3 | Config invalid |
| 4 | Analysis failed |
| 5 | Dataset download failed |
| 10 | Run not found |
| 11 | Plugin not found |
| 12 | Adapter validation failed |
| 20 | System error (unexpected) |

---

## 5. CLI Design Principles

1. **No positional arguments with ambiguous meanings** — use flags for overrides
2. **`--help` must tell the full story** — no hidden flags
3. **Exit codes are machine-readable** — scriptable, testable
4. **`--json` flag on all list/info commands** — for external consumption
5. **`--dry-run` on destructive commands** — clean, delete
6. **Consistent flag naming** — `--num-worlds` not `--num_worlds` or `--numWorlds`

---

> **Next**: `docs/config.md` — YAML Configuration Specification
