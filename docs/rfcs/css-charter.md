# CSS Charter v0.1

> Capability Schema Standard — A shared language for world model reliability.
>
> **Status**: Draft · **Date**: 2026-07-01 · **Author**: CSS Editorial Board (provisional)

---

## One Sentence

**CSS does not replace world model benchmarks. It gives them a shared language.**

---

## Three Entities

| Entity | Role | Boundary |
|--------|------|----------|
| **CSS Spec** | Open standard — defines Capability semantics | Schema YAML only. No code. No normalization algorithm. |
| **wm_reliability** | Reference implementation — proves the Spec is implementable | Python package. Conforms to CSS Spec. Has no interpretation authority over it. |
| **TraceOS** | Consumer platform — runs CSS-conformant evaluations | Depends on CSS. CSS does not depend on it. |

---

## Three Constitutional Axioms

| # | Axiom | Meaning |
|---|-------|---------|
| **1** | Capability is the only stable abstraction | All code changes. Capability definitions stay. |
| **2** | Metrics do not define Capability. They only witness it. | `observed_by` is a binding, not a definition. |
| **3** | Models are replaceable. Capability is not. | Any WorldModel ABC passes the same CapabilityQuery. |

---

## Scope: What CSS Is and Is Not

**CSS is responsible for** defining, observing, and expressing World Model Capability.

| Scenario | Answer | Reason |
|----------|--------|--------|
| Define Capability semantics | ✅ Core | CSS's reason to exist |
| Define Metric mathematical definitions | ✅ Core | Math is semantics |
| Publish `observed_by` lists | ✅ Core | Declarative binding |
| Score normalization algorithms | ❌ | Implementation strategy, not semantics |
| Leaderboard / rankings | ❌ | Benchmark territory |
| Training recipe / model card | ❌ | Reproducibility audit territory |
| AI Safety assessment | ⚠️ | Allowed as a **separate Capability Domain**, never in World Model Core |
| LLM evaluation | ❌ | Outside World Model scope |
| Auto-finetuning service | ❌ | Product built on CSS, not CSS itself |

---

## Spec vs. Implementation Boundary

| Content | CSS Spec Repo | wm_reliability |
|---------|:---:|:---:|
| `temporal_stability.yaml` (declarative definition) | ✅ | — |
| `observed_by` list (metric/predictor names) | ✅ | — |
| Metric mathematical formula (e.g., ΔPSNR equation) | ✅ | — |
| Score normalization logic | — | ✅ (as Recommended Profile) |
| Python implementation of Metric / Predictor | — | ✅ |
| Conformance test suite | ✅ | ✅ (co-located, Spec-owned) |

---

## Capability Evolution Policy

| Change Type | Allowed? | Rule |
|-------------|----------|------|
| Add new metric/predictor to `observed_by` | ✅ | Backward-compatible. No version bump. |
| Semantic change to how Capability is defined | ⚠️ | Requires new Capability version (e.g., `temporal_stability v2`). Old version preserved. Report MUST label version. |
| Remove a Capability | ❌ | Capabilities are immutable once published. Deprecate, never delete. |

---

## New Capability Acceptance Criteria

A proposed Capability enters the CSS Spec only when:

1. ✅ **At least two different World Model architectures** produce valid Scores through it (model-independence verified).
2. ✅ **At least one external team** (non-author) has adopted or reproduced the result.

Until v1.0 is declared, all Capabilities carry the label: **CSS v0.x (Experimental Draft)**.

---

## v1.0 Declaration Gate

CSS v1.0 is declared when **both** conditions are met:

| Condition | What it proves |
|-----------|---------------|
| ≥ 2 World Model adapters validated | Model independence |
| ≥ 1 external team adopted CSS | Community recognition |

Before both are met, the project is labeled `v0.x (Experimental Draft)`.

---

## Conformance

- Anyone may claim they "use CSS."
- **Only those who pass the CSS Conformance Test may claim "CSS Conformant."**
- The Conformance Test is owned by the CSS Spec repo.
- `wm_reliability` is the **Reference Implementation** — it has authority as a correctness baseline, but has **no interpretation authority** over the Spec. Spec > implementation, always.

---

## Governance

| Phase | Governance Model |
|-------|-----------------|
| **v0.x** (current) | BDFL (Benevolent Dictator for Life) — single maintainer |
| **v1.0** | 2-person Editorial Board — all Spec changes require dual approval |
| **Mature** | Independent foundation or neutral org — board expands |

**Succession plan**: Defined at v1.0. Not before.

---

## Repository Structure

```
css-spec/                          # CSS Spec (open standard)
├── capabilities/
│   └── temporal_stability.yaml    # One Capability per file
├── conformance/
│   └── test_temporal_stability.py # Conformance test suite
├── CHANGELOG.md
├── GOVERNANCE.md
└── README.md

wm_reliability/                    # Reference Implementation
├── capability/
│   └── schema.py                  # CapabilitySchema Object Model (SSOT)
├── observer/
│   ├── metric.py                  # ΔPSNR, etc.
│   └── predictor.py              # flow_instability, etc.
├── adapter/
│   ├── base.py                   # WorldModel ABC (encode/decode/step)
│   └── dreamer4.py               # First adapter
├── query/
│   └── api.py                    # CapabilityQuery fluent API
├── render/
│   └── report.py                 # HTML report generator
└── tests/
    └── test_e2e.py

traceos/                           # Consumer Platform
└── plugins/mmbench2/              # Uses wm_reliability
```

---

## CSS MVP (v0.1) Scope

| Dimension | Count | What |
|-----------|-------|------|
| Capability | 1 | `temporal_stability` |
| Adapter | 1 | Dreamer4 (MMBench2 checkpoint) |
| Observer paths | 2 | Metric (ΔPSNR) + Predictor (flow_instability) |
| Report | 1 | Unified radar + timeline |
| Query | 1 | Python fluent API (no DSL in v0.1) |

---

## License

- **CSS Spec**: Creative Commons Attribution 4.0 (CC BY 4.0)
- **wm_reliability**: MIT
- **Conformance tests**: MIT (co-located with Spec)

---

> *"CSS does not belong to any single model or any single paper. It defines a shared language for discussing world model reliability."*
