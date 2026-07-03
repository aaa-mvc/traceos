# RFC-0006: World Model Reliability Stack

> **Status**: Draft
> **Date**: 2026-07-01
> **Author**: TraceOS + MMBench2 evaluation
> **Depends on**: RFC-0001 (Experiment Spec), RFC-0002 (Plugin Interface)
> **SSOT**: Yes — World Model reliability is a new Capability domain, not a new Engine

---

## 0. Motivation

World models (Dreamer4, Cosmos, Genie, etc.) are becoming the backbone of robotics and embodied AI. But they **hallucinate** — visually fluent rollouts that diverge from ground-truth dynamics. MMBench2 showed these hallucinations are predictable and preventable. But there is **no standardized tooling** to:

1. Detect hallucinations at inference time
2. Classify failure modes (perceptual / action-marginalized / scene-diverging)
3. Generate comparable reliability reports across different world models
4. Track reliability degradation over training runs

This RFC defines the **World Model Reliability Stack** — a TraceOS-native plugin that turns hallucination detection into a repeatable, reportable experiment.

---

## 1. Design Philosophy

```
Traditional approach:    "Run MMBench2 benchmark, get a number"
Our approach:            "Reliability is a capability dimension of any world model"

Traditional:             One-time paper replication
Ours:                    Continuous reliability monitoring across models, runs, and domains

Traditional:             Tied to Dreamer4 architecture
Ours:                    Adapter pattern — plug in any world model
```

### Core Insight

The MMBench2 paper provides three assets we can extract **without replicating training**:

| Paper Asset | What we take | Training needed? |
|-------------|-------------|-----------------|
| 350M Dreamer4 model | Use pretrained checkpoints (HF) | ❌ No |
| Hallucination predictors (u_r, u_f, u_s) | Port `uncertainty.py` to standalone SDK | ❌ No |
| MMBench2 dataset (114GB) | Use as evaluation corpus for any WM | ❌ No |
| Coverage-aware training | Skip — this requires 8×H100 | ✅ Yes (skip) |

**Zero-training strategy**: We never train. We evaluate pretrained checkpoints, collect hallucination signals, and generate reliability reports. This is 100% compatible with TraceOS's existing EvaluatorAdapter + Analyzer pipeline.

---

## 2. Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────┐
│                     World Model Reliability Stack                     │
│                                                                      │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────────┐ │
│  │  wm_reliability/   │  │  traceos-mmbench2/ │  │  adapters/     │ │
│  │  (standalone SDK)  │  │  (TraceOS plugin)  │  │  (per-model)   │ │
│  │                    │  │                    │  │                │ │
│  │  • uncertainty.py  │  │  • MMBench2Dataset │  │  • dreamer4.py │ │
│  │  • predictors.py   │  │  • ReliabilityEval │  │  • cosmos.py   │ │
│  │  • classifier.py   │  │  • ReliabilityAnaly│  │  • genie.py    │ │
│  │  • calibration.py  │  │  • wm_config.yaml  │  │  • openvla.py  │ │
│  │  • reporter.py     │  │                    │  │                │ │
│  └────────┬───────────┘  └────────┬───────────┘  └───────┬────────┘ │
│           │                       │                       │          │
│           └───────────────────────┼───────────────────────┘          │
│                                   │                                  │
│                           TraceOS Engine                             │
│                   (Experiment → Run → Artifact → Report)             │
└──────────────────────────────────────────────────────────────────────┘
```

### Layer Responsibilities

| Layer | Package | Dependency | Audience |
|-------|---------|------------|----------|
| **Reliability SDK** | `wm_reliability` | torch only | Any Python project wanting hallucination detection |
| **TraceOS Plugin** | `traceos/plugins/mmbench2` | TraceOS + wm_reliability | TraceOS users running reliability experiments |
| **Model Adapters** | `wm_reliability/adapters` | Per-model deps | Model developers adding their WM to the framework |

---

## 3. Reliability SDK (`wm_reliability/`)

Standalone pip-installable package. Zero dependency on TraceOS.

### 3.1 Abstract WorldModel Interface

```python
# wm_reliability/world_model.py
from abc import ABC, abstractmethod
import torch
from typing import Optional

class WorldModel(ABC):
    """Any generative world model that produces action-conditioned futures."""

    @abstractmethod
    def encode(self, frames: torch.Tensor) -> torch.Tensor:
        """Encode (B,T,C,H,W) → (B,T,n_spatial,d_spatial) packed latent."""
        ...

    @abstractmethod
    def decode(self, latent: torch.Tensor) -> torch.Tensor:
        """Decode (B,T,n_spatial,d_spatial) → (B,T,C,H,W) frames."""
        ...

    @abstractmethod
    def predict_next_latent(
        self,
        past_latents: torch.Tensor,       # (B,t,n_spatial,d_spatial)
        actions: torch.Tensor,             # (B,t+1,A)
    ) -> torch.Tensor:
        """Predict next packed latent z_{t+1}. Returns (B,n_spatial,d_spatial)."""
        ...

    @abstractmethod
    def rollout(
        self,
        initial_frames: torch.Tensor,      # (B,T_ctx,C,H,W)
        actions: torch.Tensor,             # (B,T_rollout,A)
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Autoregressive rollout. Returns (frames, latents)."""
        ...

    @property
    @abstractmethod
    def metadata(self) -> dict:
        """{name, version, checkpoint, n_params, resolution, latent_dim, ...}"""
        ...
```

### 3.2 Hallucination Predictors

```python
# wm_reliability/predictors.py
import torch
from .world_model import WorldModel

@torch.no_grad()
def tokenizer_roundtrip_residual(wm: WorldModel, z_pred: torch.Tensor) -> torch.Tensor:
    """u_r: RMS(z_pred - encode(decode(z_pred))). High = off-manifold latent."""
    frames = wm.decode(z_pred.unsqueeze(1))[:, 0]  # (B,C,H,W)
    z_recon = wm.encode(frames.unsqueeze(1))[:, 0]  # (B,...)
    return (z_pred - z_recon).pow(2).mean(dim=tuple(range(1, z_pred.dim()))).sqrt()

@torch.no_grad()
def flow_instability(
    wm: WorldModel,
    past: torch.Tensor,
    actions: torch.Tensor,
    n_seeds: int = 5,
) -> torch.Tensor:
    """u_f: Mean RMS change in x1_hat across tail half of denoising steps.
    High = model keeps revising prediction → likely OOD."""
    # Implementation detail: depends on model exposing denoising trajectory
    ...

@torch.no_grad()
def cross_seed_variance(
    wm: WorldModel,
    past: torch.Tensor,
    actions: torch.Tensor,
    n_seeds: int = 10,
) -> torch.Tensor:
    """u_s: Per-element variance of z_{t+1} across N diffusion seeds.
    High = model is uncertain about this transition."""
    predictions = []
    for _ in range(n_seeds):
        z_next = wm.predict_next_latent(past, actions)
        predictions.append(z_next)
    stacked = torch.stack(predictions, dim=1)  # (B,N,...)
    return stacked.float().var(dim=1).mean(dim=tuple(range(1, stacked.dim()-1)))

def motion_normalized(u_raw: torch.Tensor, motion: torch.Tensor, eps: float = 1e-3) -> torch.Tensor:
    """Normalize hallucination score by latent-space motion.
    Avoids flagging high-motion (but well-modeled) transitions."""
    return u_raw / motion.clamp(min=eps)
```

### 3.3 Failure Classifier

```python
# wm_reliability/classifier.py
from enum import Enum
from dataclasses import dataclass

class FailureMode(Enum):
    PERCEPTUAL = "perceptual"            # u_r high → tokenizer failure
    ACTION_MARGINALIZED = "action_marginalized"  # action shuffle ratio ≤ 1.1
    SCENE_DIVERGING = "scene_diverging"  # rollout ΔPSNR ≤ 0
    NORMAL = "normal"

@dataclass
class FrameDiagnosis:
    """Per-frame hallucination diagnosis."""
    frame_idx: int
    u_r: float          # tokenizer round-trip residual (raw)
    u_f: float          # flow instability
    u_s: float          # cross-seed variance
    u_r_norm: float     # motion-normalized u_r
    motion: float       # latent-space motion magnitude
    action_shuffle_ratio: float  # flow MSE ratio vs shuffled actions
    rollout_psnr: float           # PSNR vs ground-truth (if available)
    failure_mode: FailureMode

def classify_frame(
    u_r_norm: float,
    u_f: float,
    u_s: float,
    action_shuffle_ratio: float,
    rollout_psnr: float | None = None,
    *,
    z_yellow: float = 1.0,
    z_red: float = 2.5,
) -> FailureMode:
    """Classify a single frame's hallucination mode based on three signals."""
    ...
```

### 3.4 Calibration

```python
# wm_reliability/calibration.py
import numpy as np

class CalibrationBaseline:
    """Median/MAD baseline for anomaly detection on hallucination signals."""

    def __init__(self, calibration_steps: int = 50):
        self.samples: list[float] = []
        self.target = calibration_steps
        self._fitted = False

    def observe(self, value: float) -> None:
        if not self._fitted:
            self.samples.append(value)

    @property
    def is_calibrated(self) -> bool:
        return len(self.samples) >= self.target

    def classify(self, value: float, *, z_yellow: float = 1.0, z_red: float = 2.5) -> str:
        """green / yellow / red based on z-score against fitted baseline."""
        if not self.is_calibrated:
            return "calibrating"
        arr = np.asarray(self.samples, dtype=np.float64)
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) * 1.4826
        scale = max(mad, abs(med) * 0.05, 1e-8)
        z = (float(value) - med) / scale
        if z < z_yellow: return "green"
        if z < z_red: return "yellow"
        return "red"
```

### 3.5 HTML Reliability Reporter

```python
# wm_reliability/reporter.py
# Standalone HTML report generator — can be used without TraceOS
# But also plugs into TraceOS's Jinja2 reporter as a panel

def generate_reliability_report(
    episodes: list[list[FrameDiagnosis]],
    wm_metadata: dict,
    output_path: str,
) -> str:
    """Generate a self-contained HTML reliability report.
    
    Sections:
      1. World Model Identity (name, checkpoint, architecture, n_params)
      2. Reliability Summary (hallucination rate, failure mode distribution)
      3. Per-Domain Breakdown (which domains are most reliable?)
      4. Signal Correlation (u_r vs u_f vs u_s scatter matrix)
      5. Rollout Gallery (side-by-side: ground-truth vs predicted, color-coded by risk)
      6. Calibration Report (baseline fit quality, drift detection)
    """
    ...
```

---

## 4. TraceOS Plugin (`traceos/plugins/mmbench2/`)

### 4.1 Directory Structure

```
traceos/plugins/mmbench2/
├── __init__.py
├── dataset.py            # MMBench2Dataset — downloads/loads from HF
├── evaluator.py          # ReliabilityEvaluator — runs WM checkpoint, collects signals
├── analyzer.py           # ReliabilityAnalyzer — hallucination analysis dimensions
├── world_model_schema.yaml  # Capability schema: "world_model" domain
├── config.yaml           # Default MMBench2 plugin config
└── adapters/
    ├── __init__.py
    ├── dreamer4.py       # Dreamer4 WorldModel adapter
    ├── base.py           # WorldModel → wm_reliability.WorldModel bridge
    └── template.py       # Copy-paste template for new model adapters
```

### 4.2 MMBench2 DatasetAdapter

```python
# traceos/plugins/mmbench2/dataset.py
from traceos.adapter_sdk.base import DatasetAdapter

class MMBench2Dataset(DatasetAdapter):
    adapter_id = "mmbench2"

    def download(self, spec) -> Path:
        """Download from HF: nicklashansen/mmbench2.
        Supports --subset val | expert | mixed-large | ...
        For reliability eval, default is val partition (no training data needed).
        """
        from huggingface_hub import snapshot_download
        ...

    def info(self, spec) -> dict:
        return {
            "name": "MMBench2",
            "tasks": 210,
            "domains": 10,
            "trajectories": 65600,
            "hours": 427,
            "size_gb": 114,
            "resolution": "224x224",
            "fps": 15,
        }

    def validate(self, spec) -> list[str]:
        errors = []
        if spec.params.get("subset") not in [None, "val", "expert", "mixed-large", "mixed-small", "zeros", "test"]:
            errors.append("subset must be one of: val, expert, mixed-large, mixed-small, zeros, test")
        return errors
```

### 4.3 Reliability EvaluatorAdapter

This is the core — **no training, evaluation only**.

```python
# traceos/plugins/mmbench2/evaluator.py
from traceos.adapter_sdk.base import EvaluatorAdapter
from traceos.core.events import Event, EventType
from wm_reliability.predictors import tokenizer_roundtrip_residual, flow_instability, cross_seed_variance
from wm_reliability.classifier import classify_frame, FrameDiagnosis, FailureMode
from wm_reliability.calibration import CalibrationBaseline

class ReliabilityEvaluator(EvaluatorAdapter):
    adapter_id = "mmbench2"

    def evaluate(self, run, spec, artifacts_dir) -> dict:
        """
        For each task in spec.tasks:
          1. Load WM checkpoint via adapter
          2. For each episode:
             a. Encode initial frame from dataset
             b. Autoregressive rollout with ground-truth actions
             c. At each step, compute u_r, u_f, u_s
             d. Classify hallucination mode
             e. Compare rollout PSNR vs ground-truth
          3. Aggregate per-task, per-domain, per-failure-mode

        Returns EvaluationResult extended with:
          - hallucination_rate: float
          - failure_mode_distribution: {perceptual: N, action_marginalized: N, scene_diverging: N}
          - per_frame_diagnoses: list[FrameDiagnosis]
          - calibration_report: {...}
        """
        ...

    def validate(self, spec) -> list[str]:
        ...
```

### 4.4 Reliability Analyzer

Adds a new capability domain: `world_model`.

```python
# traceos/plugins/mmbench2/analyzer.py
from traceos.analytics.base import Analyzer

class ReliabilityAnalyzer(Analyzer):
    analyzer_id = "mmbench2-reliability"

    def analyze(self, run) -> dict:
        """
        Reads evaluation result, produces reliability analysis:

        capability:
          perceptual_fidelity:
            label: "Perceptual Fidelity"
            value: 1.0 - perceptual_hallucination_rate
            metrics: {psnr_seen, psnr_unseen, lpips_seen, lpips_unseen}
          action_conditioning:
            label: "Action Conditioning"
            value: action_shuffle_ratio_normalized
            metrics: {action_shuffle_ratio, action_ignored_rate}
          temporal_stability:
            label: "Temporal Stability"
            value: 1.0 - scene_divergence_rate
            metrics: {rollout_dpsnr_mean, divergence_rate_at_16_steps, divergence_rate_at_32_steps}
          uncertainty_calibration:
            label: "Uncertainty Calibration"
            value: calibration_quality_score
            metrics: {spearman_rho_ur_vs_psnr, spearman_rho_uf_vs_psnr, spearman_rho_us_vs_psnr}

        failure:
          schema: world_model_hallucination
          total_failures: N
          categories:
            perceptual: N
            action_marginalized: N
            scene_diverging: N

        recommendations:
          - If perceptual rate > 0.3: "Tokenizer fine-tuning recommended (Table 3 ...)"
          - If action_marginalized > 0.2: "Action conditioning strength may be insufficient"
          - If scene_diverging > 0.5: "Coverage-aware training with curiosity rewards suggested"
        """
        ...

    def validate_schema(self, capability_schema: str) -> bool:
        return capability_schema in ("world_model", "robotics", "agent")
```

### 4.5 World Model Capability Schema

```yaml
# traceos/plugins/mmbench2/world_model_schema.yaml
domain: world_model
description: >
  World Model Reliability dimensions.
  Measures how well a generative world model maintains visual fidelity,
  respects action conditioning, and produces temporally stable rollouts.

capabilities:
  - id: wm_perceptual_fidelity
    label: "Perceptual Fidelity"
    description: "How accurately the tokenizer reconstructs observations"
    weight: 0.30
    metrics:
      - met_psnr_seen
      - met_psnr_unseen
      - met_lpips_seen
      - met_lpips_unseen
      - met_perceptual_hallucination_rate

  - id: wm_action_conditioning
    label: "Action Conditioning"
    description: "How strongly the dynamics model responds to actions"
    weight: 0.25
    metrics:
      - met_action_shuffle_ratio
      - met_action_ignored_rate

  - id: wm_temporal_stability
    label: "Temporal Stability"
    description: "How long rollouts stay close to ground-truth dynamics"
    weight: 0.25
    metrics:
      - met_rollout_dpsnr_mean
      - met_divergence_rate_t16
      - met_divergence_rate_t32

  - id: wm_uncertainty_calibration
    label: "Uncertainty Calibration"
    description: "How well hallucination predictors correlate with actual rollout error"
    weight: 0.20
    metrics:
      - met_spearman_rho_ur
      - met_spearman_rho_uf
      - met_spearman_rho_us
```

---

## 5. Model Adapter Framework

Each world model needs a thin adapter implementing the `WorldModel` ABC.

### 5.1 Dreamer4 Adapter (Reference Implementation)

```python
# traceos/plugins/mmbench2/adapters/dreamer4.py
from wm_reliability.world_model import WorldModel
import torch

class Dreamer4WorldModel(WorldModel):
    """Adapter for MMBench2's Dreamer4 checkpoint (350M params, 224x224)."""

    def __init__(self, tokenizer_ckpt: str, dynamics_ckpt: str, device: str = "cuda"):
        # Load tokenizer (Encoder + Decoder) and Dynamics from MMBench2 checkpoints
        # Reuses model.py architecture definitions
        ...

    # implement encode, decode, predict_next_latent, rollout, metadata
    ...
```

### 5.2 Cosmos Adapter (Future)

```python
# traceos/plugins/mmbench2/adapters/cosmos.py
class CosmosWorldModel(WorldModel):
    """Adapter for NVIDIA Cosmos world model (Cosmos-CV8x8x8 tokenizer)."""
    # Cosmos has different latent dims (2048 vs Dreamer4's 4096)
    # encode/decode map to Cosmos VAE
    # predict_next_latent wraps Cosmos diffusion dynamics
    ...
```

### 5.3 Why Adapters Matter

| World Model | Tokenizer | Latent Dim | Frames | Action Space | Adapter Lines |
|-------------|-----------|------------|--------|-------------|---------------|
| Dreamer4 (MMBench2) | Causal ViT MAE | 64×tanh, 4096 tok | 224×224 | 1-16 cont | ~200 (reference) |
| Cosmos | 3D VAE (CV8x8x8) | 2048 | 256×256 | — | ~150 |
| Genie | ST-Transformer | varies | 160×160 | discrete | ~200 |
| OpenVLA | SigLIP + DinoV2 | 729+256 tok | 224×224 | 7-dof arm | ~250 |

The predictor code (`wm_reliability/predictors.py`) is **adapter-agnostic** — it only calls `wm.encode()`, `wm.decode()`, `wm.predict_next_latent()`. Adding a new model = implementing these 4 methods.

---

## 6. Experiment Config

```yaml
# configs/wm_reliability_dreamer4.yaml
experiment:
  name: "dreamer4-reliability-baseline"
  description: "Baseline reliability assessment of MMBench2 Dreamer4 (350M)"

dataset:
  plugin: mmbench2
  name: mmbench2
  version: latest
  format: parquet
  splits: [val]
  cache_dir: ./cache/mmbench2
  params:
    subset: val           # only download 1 partition (~14GB)
    tasks: 10             # evaluate on 10 tasks (seeds 0-4 each)
    episodes_per_task: 5

model:
  plugin: mmbench2
  architecture: dreamer4
  checkpoint: combined    # base | coverage_aware | combined
  config:
    tokenizer_ckpt: ./checkpoints/combined/tokenizer.pt
    dynamics_ckpt: ./checkpoints/combined/dynamics.pt
    resolution: [224, 224]
    latent_dim: 4096
    packing_factor: 2

trainer:
  plugin: noop            # ★ No training — evaluate only
  # NoopTrainer: skips the TRAINING stage entirely
  # Run lifecycle: PREPARING → EVALUATING → ANALYZING → COMPLETED

evaluation:
  plugin: mmbench2
  seed: 42
  save_video: true
  metrics:
    - psnr
    - lpips
    - action_shuffle_ratio
    - rollout_dpsnr
    - hallucination_rate
    - u_r
    - u_f
    - u_s
  tasks:
    - id: "tsk_reliability_val"
      name: reliability_val
      type: benchmark
      num_episodes: 50       # 10 tasks × 5 seeds
      timeout_per_episode: 300
      params:
        rollout_steps: 64
        compute_hallucination_every: 1
        calibration_steps: 50

analysis:
  capability_schema: world_model    # ★ New domain
  dimensions:
    - { id: "wm_perceptual_fidelity", name: perceptual_fidelity, label: "Perceptual Fidelity", weight: 0.30,
        metrics: [met_psnr_seen, met_psnr_unseen, met_lpips_seen, met_perceptual_hallucination_rate] }
    - { id: "wm_action_conditioning", name: action_conditioning, label: "Action Conditioning", weight: 0.25,
        metrics: [met_action_shuffle_ratio, met_action_ignored_rate] }
    - { id: "wm_temporal_stability", name: temporal_stability, label: "Temporal Stability", weight: 0.25,
        metrics: [met_rollout_dpsnr_mean, met_divergence_rate_t16] }
    - { id: "wm_uncertainty_calibration", name: uncertainty_calibration, label: "Uncertainty Calibration", weight: 0.20,
        metrics: [met_spearman_rho_ur, met_spearman_rho_uf, met_spearman_rho_us] }
  failure_taxonomy: world_model_hallucination
  radar: true

artifacts:
  checkpoint: false        # No training → no checkpoint
  videos: true             # Rollout videos with hallucination overlay
  metrics: true
  logs: true
  summary: true
  report: true
  analysis: true

metadata:
  tags: [world-model, reliability, hallucination, mmbench2, dreamer4]
  authors: [traceos-team]
  project: wm-reliability
```

---

## 7. Run Lifecycle (Modified for No-Training)

```
PENDING ──→ PREPARING ──→ EVALUATING ──→ ANALYZING ──→ COMPLETED
   │            │              │              │              │
   └── NoopTrainer skips TRAINING stage entirely

Event Flow:
  experiment.created
  → dataset.download.started → dataset.download.completed → dataset.prepared
  → evaluation.started
      → evaluation.episode_completed (×50)
          payload: {episode_id, task, u_r, u_f, u_s, psnr, failure_mode}
      → evaluation.completed
  → report.generated
  → analysis.completed
      payload: {capability: {...}, failure: {...}, recommendations: [...]}
  → run.completed
```

---

## 8. HTML Report Extensions

TraceOS already has a Jinja2 HTML reporter. The reliability stack adds:

### New Report Panel: Reliability Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│  🌐 World Model Reliability Report                          │
│  Model: Dreamer4 (350M)  │  Checkpoint: combined  │  Date   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
│  │Perceptual│ │  Action  │ │ Temporal │ │ Uncertainty  │  │
│  │ Fidelity │ │Condition.│ │Stability │ │ Calibration  │  │
│  │  0.87    │ │  0.72    │ │  0.65    │ │   0.91       │  │
│  │  ████▌  │ │  ███▌   │ │  ███▎   │ │   ████▋     │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │
│                                                             │
│  Radar Chart: [Perceptual, Action, Temporal, Calibration]   │
│                                                             │
│  Failure Mode Distribution:                                 │
│  ████████████ Perceptual (12%)                              │
│  ██████ Action-Marginalized (6%)                            │
│  ████████████████████ Scene-Diverging (22%)                 │
│  ██████████████████████████████████████████████ Normal (60%)│
│                                                             │
│  Hallucination Signal Correlation:                          │
│  u_r vs ΔPSNR: ρ=0.78  u_f vs ΔPSNR: ρ=0.82               │
│  u_s vs ΔPSNR: ρ=0.76                                       │
│                                                             │
│  Per-Task Breakdown:                                        │
│  ┌──────────────────┬────────┬────────┬────────┬─────────┐ │
│  │ Task             │ u_r    │ u_f    │ u_s    │ Status  │ │
│  ├──────────────────┼────────┼────────┼────────┼─────────┤ │
│  │ walker-stand     │ 0.023  │ 0.15   │ 0.08   │ 🟢      │ │
│  │ ms-pick-apple    │ 0.187  │ 0.42   │ 0.31   │ 🔴      │ │
│  │ cheetah-run      │ 0.045  │ 0.22   │ 0.12   │ 🟡      │ │
│  │ ...              │        │        │        │         │ │
│  └──────────────────┴────────┴────────┴────────┴─────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 9. Implementation Roadmap

### Phase 1: Standalone SDK (Week 1-2)

| Step | Deliverable | Effort |
|------|------------|--------|
| 1.1 | Port `uncertainty.py` from MMBench2 → `wm_reliability/predictors.py` with abstract `WorldModel` ABC | 2 days |
| 1.2 | Extract `classifier.py` + `calibration.py` from interactive.py logic | 1 day |
| 1.3 | Write `wm_reliability/reporter.py` standalone HTML generator | 2 days |
| 1.4 | Write `tests/test_predictors.py` with synthetic latents | 1 day |
| 1.5 | Publish `wm-reliability` on PyPI (`pip install wm-reliability`) | 0.5 day |

### Phase 2: Dreamer4 Adapter (Week 2-3)

| Step | Deliverable | Effort |
|------|------------|--------|
| 2.1 | `adapters/dreamer4.py` — wraps MMBench2 model.py Encoder/Decoder/Dynamics | 2 days |
| 2.2 | Integration test: load combined checkpoint, run 1 rollout, verify u_r/u_f/u_s values match paper Table 2 | 1 day |
| 2.3 | Benchmark: 10 tasks × 5 episodes, compare failure mode distribution to paper Figure 5 | 1 day |

### Phase 3: TraceOS Plugin (Week 3-4)

| Step | Deliverable | Effort |
|------|------------|--------|
| 3.1 | `MMBench2Dataset` — download val partition from HF | 1 day |
| 3.2 | `ReliabilityEvaluator` — full eval pipeline per spec | 2 days |
| 3.3 | `ReliabilityAnalyzer` — with `world_model` capability schema | 1.5 days |
| 3.4 | `wm_config.yaml` — experiment config template | 0.5 day |
| 3.5 | End-to-end: `experiment run configs/wm_reliability_dreamer4.yaml` → `outputs/<run-id>/report.html` | 1 day |

### Phase 4: Multi-Model (Week 5+)

| Step | Deliverable | Effort |
|------|------------|--------|
| 4.1 | `adapters/cosmos.py` | 2 days |
| 4.2 | Compare run: Dreamer4 vs Cosmos on same 10 tasks → `outputs/comparison_report.html` | 1 day |
| 4.3 | `adapters/genie.py` (if API available) | TBD |

---

## 10. Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|-----------|
| MMBench2 checkpoints removed from HF | Blocker — cannot run Dreamer4 adapter | Mirror to personal HF org; 3 variants × 2 files each |
| `model.py` API changes in MMBench2 upstream | Dreamer4 adapter breaks | Pin to commit hash; adapter imports from bundled copy |
| u_f requires denoising trajectory access | Some WMs don't expose intermediate steps | Fall back to u_r + u_s only; note in report |
| 114GB dataset too large for quick eval | Slow adoption | `--subset val` downloads only ~14GB; 10 tasks = sufficient |
| World model field moves fast (Genie 2, Cosmos 2...) | Adapter maintenance burden | Adapter SDK is <200 lines per model; community can contribute |

---

## 11. Success Criteria

After Phase 3, the following command must work:

```bash
# One command: download checkpoint → evaluate → analyze → report
experiment run configs/wm_reliability_dreamer4.yaml

# Output:
# outputs/<run-id>/
#   eval/summary.json          ← hallucination_rate, failure_modes, per-task u_r/u_f/u_s
#   analysis.json               ← capability scores + recommendations
#   report.html                 ← interactive reliability dashboard
#   events.jsonl                ← full audit trail

# Compare two models:
experiment compare run_<dreamer4> run_<cosmos> --dimensions wm_*

# List reliability runs:
experiment runs list --tag world-model
```

---

## 12. Relationship to MMBench2

| What we use | What we DON'T use |
|-------------|-------------------|
| ✅ Pretrained checkpoints (3 variants) | ❌ Training pipeline (8×H100) |
| ✅ Hallucination predictor logic (178 lines) | ❌ Coverage-aware training |
| ✅ Dataset (val partition: ~14GB) | ❌ Full 8TB preprocessed dataset |
| ✅ Failure mode taxonomy (3 types) | ❌ Curiosity-driven data collection |
| ✅ Task definitions + metadata (tasks.json) | ❌ CEM planning evaluation |

**This is not paper replication. It's asset extraction for a higher-level tool.**

---

> **Next**: Write `traceos/plugins/mmbench2/__init__.py` scaffold + `wm_reliability/predictors.py`
