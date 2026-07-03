# TraceOS — Project Retrospective

**2026-06-29 → 2026-07-02** | Duration: 4 days | Status: v0.1.0 Shipped

---

## 1. Timeline

| Date | Phase | Key Event |
|------|-------|-----------|
| 06-29 | Discovery | Evaluated ABC-130K paper, cloned `amazon-far/abc` |
| 06-29 | Vision | Five unifications, North Star: "Experiment as Standardized Asset" |
| 06-29 | Architecture | RFC-0001, Mission, 6-Sprint plan, SSGS, 6 Gates |
| 06-29 | Sprint 0 | 6 architecture docs, Gate 0 signed |
| 06-29 | Sprint 1 | CLI skeleton, Adapter SDK, 39 tests |
| 06-29 | Sprint 2 | SSGS: ABC + Mock adapters, ParamMap, EventStore, 57 tests |
| 06-29 | Sprint 3 | Artifact layout, RunRegistry, `experiment runs`, 75 tests |
| 06-30 | Sprint 4 | HTML/JSON reporters, Trace Report, 84 tests |
| 06-30 | Sprint 5 | Analytics Engine, 5 analyzers, `experiment compare`, 97 tests |
| 06-30 | M1 Validation | Cold-start test, A/B comparison, Dummy adapter, README fixes |
| 07-01 | Ship prep | CHANGELOG, PROJECT-REPORT, GitHub description, keywords |
| 07-02 | Ship | Pushed to aaa-mvc/traceos, upstream acknowledgment, keywords |

---

## 2. By the Numbers

| Metric | Start | End |
|--------|-------|-----|
| Python files | 0 | 84 |
| Lines of code | 0 | 3,671 |
| Tests | 0 | 97 (0 failures) |
| CLI commands | 0 | 10 |
| Adapters | 0 | 3 (Mock, ABC, Dummy) |
| RFCs | 0 | 5 |
| Architecture docs | 0 | 15 |
| Stage Gates | 0 | 6 (all passed) |
| Event types | 0 | 18 |
| Commits | 0 | 4 |

---

## 3. Key Decisions (that proved correct)

### 3.1 Start with Architecture, not Code
Sprint 0 produced zero executable code but prevented weeks of rework. The 6 documents created a stable foundation that the next 5 Sprints built on without contradiction.

### 3.2 System Stability Gate (SSGS)
Upgrading Sprint 2 from "build ABC adapter" to "define 5 system invariants" was the single most important architectural decision. When I3 (Event Completeness) was found to be "PASS*" with events defined but not emitted, the SSGS forced an immediate fix rather than deferral.

### 3.3 Mock Adapter as Verification Tool
Building a second adapter alongside the first adapter (Mock + ABC in Sprint 2) proved the Adapter SDK was correct before any real integration. The Dummy adapter later confirmed this independently.

### 3.4 Golden Demo as Immutable Anchor
`experiment run configs/mock_bottles.yaml` served as the canary through all 6 Sprints. Any change that broke it was immediately rejected.

### 3.5 Stage-Gated Development
No Sprint proceeded without Gate sign-off. Gate 0 caught 2 non-blocking issues. Gate 2 (SSGS) caught the I3 gap. Without gates, these would have been discovered weeks later.

### 3.6 Pause for Validation (M1)
The deliberate decision to stop building and start validating — cold-start testing, A/B comparison, dummy adapter — produced higher-quality feedback than another Sprint would have.

---

## 4. Mistakes and Lessons

### 4.1 YAML Structure Mismatch
The initial `bottle.yaml` and `mock_bottles.yaml` placed `dataset:` at root level instead of nested under `experiment:`. This was caught by tests, not by review. **Lesson: config files must be test-validated from day one.**

### 4.2 Windows Encoding
Unicode arrows (`→`) rendered as garbled characters on Windows terminal. Chinese characters in YAML files caused PyYAML to fail with GBK encoding errors. **Lesson: all CLI output and config files must be ASCII-only for cross-platform compatibility.**

### 4.3 Hardcoded Plugin Discovery
The `if/elif` chain in `run.py` works for 3 adapters but won't scale. Entry-points-based discovery was deferred to v0.2. **Lesson: flag architectural debt explicitly in the roadmap rather than pretending it doesn't exist.**

### 4.4 README First Draft Was Architecture-Facing
The initial README listed RFCs, documents, and modules. It answered "what is this?" but not "how do I use it?". The release edition flipped this. **Lesson: README must be product-facing from the first commit.**

### 4.5 Git Multi-Account Confusion
The push attempt to `grcasi/traceos` failed due to credential mismatch (`aaa-mvc` was the authenticated account). This wasted time. **Lesson: verify git credentials before starting the push process.**

---

## 5. What Worked Exceptionally Well

| Practice | Why It Worked |
|----------|---------------|
| RFC-0001 as SSOT | All 84 files reference one spec. Zero field conflicts. |
| Event-Driven Architecture | 18 event types, JSONL persistence, replayable. Zero dependency. |
| Adapter SDK (5 ABCs) | 3 adapters built, 0 SDK changes. Dummy adapter: 45 lines, 15 minutes. |
| ParamMap (explicit) | Deterministic by construction. 3 tests prove idempotency. |
| AnalysisObject as JSON | Consumers (CLI/HTML/Dashboard/LLM) all read the same object. No format wars. |
| 97 Tests, 0 Failures | Every Sprint had a test threshold in its DoD. |

---

## 6. What Would Be Done Differently

1. **Windows-first testing from Sprint 1** — encoding issues would have been caught earlier
2. **README as product page from day one** — not retrofitted in M1
3. **Git credential verification as a pre-push checklist item**
4. **YAML config validation as a CI-like test** — the nesting bug should never have reached `main`

---

## 7. SOP Evolution Triggered

This retrospective directly feeds SOP-001 v2.0. Specific additions:

- **Layer 7: Validation Phase** (cold-start, A/B, dummy adapter, user test kit)
- **Layer 8: Ship Phase** (CHANGELOG, PROJECT-REPORT, GitHub description, keywords, upstream acknowledgment)
- **Git credential pre-check**
- **ASCII-only constraint for CLI output and config files**
- **README product-facing from first commit**
- **YAML config test validation**

---

## 8. Project Status

**TraceOS v0.1.0 — SHIPPED.**

- Repository: `https://github.com/aaa-mvc/traceos`
- All 5 Final Acceptance Tests: PASS
- Golden Demo: `experiment run configs/mock_bottles.yaml`
- Upstream acknowledged: `amazon-far/abc`
