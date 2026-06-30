# TraceOS Configuration Specification v1.0

> **Sprint**: 0
> **References**: RFC-0001 (Experiment Specification)

---

## 1. YAML Schema

```yaml
# experiment.yaml — Complete TraceOS experiment configuration
# All fields reference RFC-0001 definitions.

# ── Experiment ────────────────────────────────────────────
experiment:
  id: <uuid7>                    # required
  name: <string>                 # required, human-readable
  description: <string>          # optional
  version: <string>              # optional, default "1.0.0"
  created: <ISO 8601>            # optional, auto-generated

# ── Dataset ───────────────────────────────────────────────
dataset:
  id: <uuid7>                    # required
  plugin: <string>               # required: "abc" | "lerobot" | "openx" | "mock"
  name: <string>                 # required: task/dataset identifier
  version: <string>              # optional, default "latest"
  format: <string>               # optional: "mcap" | "hdf5" | "tfrecord"
  splits: <list>                 # optional, default ["train", "val"]
  cache_dir: <path>              # optional, default "./cache"
  params: <dict>                 # optional, plugin-specific

# ── Model ─────────────────────────────────────────────────
model:
  id: <uuid7>                    # required
  plugin: <string>               # required: "abc" | "act" | "openvla" | "mock"
  architecture: <string>         # required: "dit-xl" | "dit-l" | "act-base"
  checkpoint: <path|null>        # optional: pretrained weights path
  config: <dict>                 # optional, architecture hyperparams
    hidden_size: <int>           #   e.g. 1536
    depth: <int>                 #   e.g. 32
    num_heads: <int>             #   e.g. 24
    # ...plugin-specific fields

# ── Environment ───────────────────────────────────────────
environment:
  id: <uuid7>                    # required
  type: <string>                 # required: "sim" | "real" | "sim+real"
  simulator: <string|null>       # optional: "mujoco" | "isaac"
  robot:                         # optional
    name: <string>               #   "yam" | "franka" | "ur5"
    dof: <int>
    gripper: <string>            #   "parallel_jaw" | "suction"
    urdf_path: <path|null>
  cameras:                       # optional
    - name: <string>             #   "top" | "left_wrist" | "right_wrist"
      width: <int>               #   e.g. 224
      height: <int>              #   e.g. 224
      fps: <int>                 #   e.g. 30
  randomization: <dict>          # optional, domain rand params

# ── Trainer ───────────────────────────────────────────────
trainer:
  id: <uuid7>                    # required
  plugin: <string>               # required
  batch_size: <int>              # required, e.g. 90
  steps: <int>                   # required, e.g. 75000
  learning_rate: <float>         # required, e.g. 1.0e-4
  gpus: <int>                    # required, e.g. 8
  mixed_precision: <string>      # optional, default "bf16"
  optimizer:                     # required
    type: <string>               #   "adamw" | "sgd" | ...
    beta1: <float>               #   e.g. 0.9
    beta2: <float>               #   e.g. 0.95
    weight_decay: <float>        #   e.g. 0.01
  scheduler:                     # required
    type: <string>               #   "linear_warmup" | "cosine" | ...
    warmup_steps: <int>          #   e.g. 1000
  log_interval: <int>            # optional, default 20
  save_interval: <int>           # optional, default 5000
  val_interval: <int>            # optional, default 2500
  early_stopping:                # optional
    patience: <int>
    metric: <string>
  params: <dict>                 # optional, plugin-specific

# ── Evaluation ────────────────────────────────────────────
evaluation:
  id: <uuid7>                    # required
  plugin: <string>               # required
  save_video: <bool>             # optional, default true
  seed: <int>                    # optional, default 20260511
  metrics: <list>                # required, e.g. ["success_rate"]
  tasks:                         # required
    - id: <uuid7>                #   required
      name: <string>             #   required
      type: <string>             #   required: "sim" | "real" | "benchmark"
      num_episodes: <int>        #   required
      timeout_per_episode: <int> #   required
      params: <dict>             #   optional

# ── Analysis ──────────────────────────────────────────────
analysis:
  id: <uuid7>                    # required
  capability_schema: <string>    # required: "robotics" | "agent" | "ocr" | "llm" | "audio"
  dimensions:                    # required
    - id: <uuid7>                #   required
      name: <string>             #   required, machine-readable
      label: <string>            #   required, human-readable
      weight: <float>            #   required, 0.0~1.0 (sum of weights = 1.0)
      metrics: <list>            #   required, metric_ids
  failure_taxonomy: <string|null> # optional
  radar: <bool>                  # optional, default true
  comparison_baselines: <list>   # optional, list of run_ids
  trend_window: <int>            # optional, default 10

# ── Artifacts ─────────────────────────────────────────────
artifacts:
  checkpoint: <bool>             # optional, default true
  videos: <bool>                 # optional, default true
  metrics: <bool>                # optional, default true
  logs: <bool>                   # optional, default true
  summary: <bool>                # optional, default true
  report: <bool>                 # optional, default true
  analysis: <bool>               # optional, default true
  retention_days: <int>          # optional, default 90

# ── Metadata ──────────────────────────────────────────────
metadata:
  id: <uuid7>                    # required
  tags: <list>                   # optional, e.g. ["bc", "bimanual"]
  authors: <list>                # optional
  project: <string>              # optional, grouping key
  priority: <string>             # optional, default "normal"
  notes: <string>                # optional
  custom: <dict>                 # optional, arbitrary key-value
```

---

## 2. Validation Rules

| Rule | Applies To |
|------|-----------|
| All `id` fields must be UUID7 format | All Specs |
| `analysis.dimensions[*].weight` must sum to 1.0 (± 1e-6) | AnalysisSpec |
| `trainer.steps` must be > 0 | TrainerSpec |
| `evaluation.tasks[*].num_episodes` must be > 0 | EvaluationSpec |
| `trainer.gpus` must be > 0 | TrainerSpec |
| `plugin` must match an installed adapter | DatasetSpec, ModelSpec, TrainerSpec, EvaluationSpec |
| `capability_schema` must match an installed schema YAML | AnalysisSpec |

---

## 3. Golden Demo Config

```yaml
# configs/bottle.yaml — Golden Demo (immutable)
experiment:
  id: "exp_bottle_golden"
  name: "bottle-golden-demo"
  description: "Golden Demo: ABC-DiT on bottles-in-bin"

dataset:
  id: "ds_bottle_golden"
  plugin: abc
  name: bottles_in_bin
  version: latest
  format: mcap
  splits: [train, val]
  cache_dir: ./cache

model:
  id: "mdl_bottle_golden"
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
  id: "env_bottle_golden"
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
  id: "trn_bottle_golden"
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
  id: "evl_bottle_golden"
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
  id: "anl_bottle_golden"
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
  id: "met_bottle_golden"
  tags: [bc, bimanual, manipulation, golden-demo]
  authors: [traceos-team]
  project: traceos-golden-demo
```

---

## 4. Config Inheritance Rule

Configs can be overridden at CLI level:

```
Priority (highest to lowest):
1. CLI flag (--batch-size 128)
2. Config YAML (training.batch_size: 90)
3. Plugin defaults (abc/config.yaml)
4. RFC-0001 defaults
```

---

> **References**: RFC-0001 for field definitions; `docs/cli.md` for CLI overrides
