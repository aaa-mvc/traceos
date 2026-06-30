# TraceOS — Sprint 2 System Stability Gate Spec (SSGS v1.0)

> **定位**: Sprint 2 不是"开发阶段"。它是 TraceOS 的系统稳定性门控层（System Stability Gate）。
>
> **唯一职责**: 确保 Adapter + ParamMap + Event 三者形成不可破坏的系统契约。
>
> **One-Line Definition**: Sprint 2 defines the System Stability Contract of TraceOS, ensuring Adapter, ParamMap, and Event system form a reproducible and non-divergent execution layer.

---

## 1. 定义（Definition）

Sprint 2 的性质：

| 它是 | 它不是 |
|------|--------|
| ✔ 系统语义边界（Structural Lock Point） | ❌ 功能模块 |
| ✔ 全系统契约定义层 | ❌ 实现阶段 |
| ✔ 不可破坏的不变量集合 | ❌ 优化阶段 |
| ✔ 后续所有 Sprint 的前置条件 | ❌ "开发 Adapter" |

---

## 2. 核心地位（System Role）

```
Sprint 0 ──→ Sprint 1 ──→ ╔══════════════════╗ ──→ Sprint 3 ──→ Sprint 4 ──→ Sprint 5
                           ║  SPRINT 2 (SSGS) ║
                           ║  System Stability ║
                           ║  Gate             ║
                           ╚══════════════════╝
                                    ↑
                           唯一关键路径（Critical Path）

If Sprint 2 fails:
  → TraceOS architecture is INVALID
  → Sprint 3–5 must be ABORTED
  → System must be REDESIGNED
```

---

## 3. 系统不变量（System Invariants）

Sprint 2 必须保证以下 5 个不变量成立。**任何一个不成立 → Sprint 2 FAIL → 系统无效。**

### I1 — Adapter Is Pure IO Layer

```
                    ┌──────────┐
    ExperimentSpec  │          │  Structured Result
    ───────────────→│ Adapter  │──────────────────→
                    │          │  Events
                    └──────────┘
```

**允许**: 读取 input、输出 structured result、emit events
**禁止**: 修改 training logic、修改 evaluation logic、引入业务决策

### I2 — ParamMap Is Single Input Contract

```
ExperimentSpec  →  ParamMap  →  Runner (ABC train.py)
                     ↑
               No implicit config
               No runtime mutation
               No hidden defaults
```

**允许**: 显式映射表、静态验证
**禁止**: implicit config、runtime mutation、hidden defaults

### I3 — Event Completeness

Adapter 每个关键行为必须产生 Event：

```
dataset.download.started   → dataset.download.completed
dataset.prepared
training.started            → training.progress*  → training.completed
                              training.checkpoint_saved*
evaluation.started          → evaluation.episode_completed* → evaluation.completed
```

**允许**: 每个状态转换产生一个 Event
**禁止**: 跳过 Event、合并 Event、延迟批量发送

### I4 — Mock Adapter = Reference Truth

Mock Adapter 不是测试工具。它是**系统语义基准**。

```
Mock Adapter 必须:
  ✔ 完整模拟 ABC Adapter 的所有行为
  ✔ 产生与 ABC Adapter 相同类型的 Event
  ✔ 输出符合相同 Artifact 结构
  ✔ 保证 Analysis 可追溯
  ✔ 确定性输出（相同输入 → 相同输出）
```

### I5 — No Cross-Layer Leakage

```
┌──────────────────────────────────────────────┐
│                  Adapter Layer               │
│  ┌────────┐  ┌────────┐  ┌──────────────┐   │
│  │Dataset │  │Trainer │  │  Evaluator   │   │
│  └────────┘  └────────┘  └──────────────┘   │
├──────────────────────────────────────────────┤ ← 硬边界
│              Analysis Layer                  │
├──────────────────────────────────────────────┤ ← 硬边界
│              Report Layer                    │
└──────────────────────────────────────────────┘
```

**Adapter 层不得影响**: Analysis Logic、Event Interpretation、Artifact Structure

---

## 4. 系统依赖关系（Critical Dependency）

```
Sprint 0 — 定义 RFC-0001（Spec） + RFC-0002（Plugin Interface）
    ↓
Sprint 1 — 实现 CLI 骨架 + Adapter SDK ABC 接口
    ↓
Sprint 2 — SSGS: 验证 Adapter + ParamMap + Event 形成不可破坏契约
    ↓ (Sprint 2 PASS 后)
Sprint 3 — Artifact & Registry（依赖 Sprint 2 的 Event 和 Artifact 结构）
    ↓
Sprint 4 — Report Pipeline（依赖 Sprint 3 的 Artifact）
    ↓
Sprint 5 — Analytics Engine（依赖 Sprint 3 的 EvaluationResult）
```

**Sprint 2 是唯一不可跳过的 Gate。** Sprint 3-5 的所有工作都建立在 Sprint 2 的契约之上。

---

## 5. Failure Contract（失败即系统无效）

```
Sprint 2 FAIL 的三种情况:

1. I1 不成立: Adapter 修改了算法代码
   → 使命违背: "不改上游"
   → 后果: TraceOS 存在性无效

2. I2 不成立: ParamMap 有 implicit default 或 runtime mutation
   → 不可复现
   → 后果: Experiment 不是标准化资产

3. I3 不成立: Event 缺失或时序错误
   → 分析不可追溯
   → 后果: AnalysisObject 可信度为零
```

**任一种情况发生 → TraceOS architecture is INVALID → 系统必须重新设计。**

---

## 6. 硬约束（Hard Constraints）

Sprint 2 期间**绝对不允许**的行为：

```
❌ 优化 training logic
❌ 改模型结构
❌ 引入新 abstraction（Adapter SDK 已在 Sprint 1 定义）
❌ 提前做 analysis engine
❌ 引入 UI / dashboard
❌ 改 Event semantics（Event 类型已在 RFC-0001 定义）
❌ 添加 "just in case" 的额外接口
❌ 修改 RFC-0001 或 RFC-0002（已冻结）
```

---

## 7. 输出物（Deliverables）

Sprint 2 **只允许**输出以下四项：

### 7.1 Adapter SDK 实现

```
experiment_os/plugins/
├── base.py           # DatasetPlugin / TrainerPlugin / EvaluatorPlugin (已定义于 Sprint 1)
├── abc/
│   ├── dataset.py    # ABCDataset: 包装 prepare.py
│   ├── trainer.py    # ABCTrainer: 包装 train.py
│   ├── evaluator.py  # ABCEvaluator: 包装 eval_policy.py
│   └── param_map.py  # 显式参数映射表
└── mock/
    ├── dataset.py    # MockDataset: 5 个假 episode
    ├── trainer.py    # MockTrainer: sleep + 假 checkpoint
    └── evaluator.py  # MockEvaluator: 随机 success_rate
```

### 7.2 ParamMap System

```python
# experiment_os/plugins/abc/param_map.py
ABC_CLI_MAP = {
    "training.batch_size":       "--batch-size",
    "training.steps":            "--train-steps",
    "training.learning_rate":    "--optim.learning-rate",
    "training.gpus":             None,       # → --nproc-per-node
    "model.architecture":        None,       # 决定 --model.hidden-size 等
    "model.config.hidden_size":  "--model.hidden-size",
    "model.config.depth":        "--model.depth",
    "model.config.num_heads":    "--model.num-heads",
    "model.config.chunk_length": "--model.chunk-length",
    "evaluation.tasks[0].num_worlds": "--num-worlds",
    # ...
}
```

约束：
- 每个映射必须显式声明（无自动反射）
- `None` 值表示需要特殊处理逻辑（必须文档化）
- 未映射的字段在 CLI 生成时报警

### 7.3 Mock Adapter

Mock Adapter = **系统语义基准**，不是测试工具。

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
```

Mock Adapter 必须满足：
- 与 ABC Adapter 产生**相同类型**的 Event
- 输出符合**相同**的 Artifact 结构
- **确定性**输出（相同输入 → 相同输出）
- ≤ 150 行 Python 代码

### 7.4 Event Stream 验证

```
每个 experiment run 必须产生完整的事件序列:
  experiment.created
  experiment.validated
  dataset.download.started → dataset.download.completed
  dataset.prepared
  training.started → training.progress* → training.completed
  evaluation.started → evaluation.episode_completed* → evaluation.completed
  report.generated
  analysis.completed
  run.completed
```

---

## 8. 验证标准（Validation Criteria）

Sprint 2 通过必须满足 4 个维度：

### 8.1 Functional（功能）

- [ ] `experiment run configs/bottle.yaml` 返回 0
- [ ] `experiment run configs/mock_bottles.yaml` 返回 0
- [ ] 两条命令的 stdout.log 完整可读

### 8.2 Structural（结构）

- [ ] ParamMap 完全确定性（相同 config → 相同 CLI args）
- [ ] 无 implicit config（所有参数必须出现在 config.yaml 或 ParamMap 中）
- [ ] 无 runtime mutation（ParamMap 在 experiment run 开始时一次性解析）

### 8.3 Traceability（可追溯）

- [ ] 每个关键行为产生对应的 Event
- [ ] Event 时间戳单调递增
- [ ] Event payload 包含足够的调试信息（至少: step number, loss, 时间戳）

### 8.4 Reproducibility（可复现）

- [ ] Mock Adapter 的 Event 类型 = ABC Adapter 的 Event 类型
- [ ] Mock Adapter 的 Artifact 结构 = ABC Adapter 的 Artifact 结构
- [ ] 相同 ExperimentSpec → 相同的 Mock Adapter 输出（确定性）

---

## 9. 验收判定（Gate 2 Sign-off）

```
Sprint 2 System Stability Gate

I1 — Adapter Is Pure IO Layer          [ ] PASS / [ ] FAIL
I2 — ParamMap Is Single Contract       [ ] PASS / [ ] FAIL
I3 — Event Completeness                [ ] PASS / [ ] FAIL
I4 — Mock Adapter = Reference Truth    [ ] PASS / [ ] FAIL
I5 — No Cross-Layer Leakage            [ ] PASS / [ ] FAIL

Functional Validation                  [ ] PASS / [ ] FAIL
Structural Validation                  [ ] PASS / [ ] FAIL
Traceability Validation                [ ] PASS / [ ] FAIL
Reproducibility Validation             [ ] PASS / [ ] FAIL

────────────────────────────────────────────────
FINAL VERDICT:

[ ] APPROVED — Sprint 2 System Stability Contract 成立
    条件: 9/9 PASS
    Sprint 3–5 可以开始

[ ] REJECTED — TraceOS architecture is INVALID
    未通过项: ___
    Sprint 3–5 must be ABORTED
    System must be REDESIGNED

────────────────────────────────────────────────
Reviewer:     __________________
Signature:    __________________
Date:         __________________
```

---

> **关联文档**:
> - `docs/gates/gate-0-signoff.md` — Gate 0 签字模板
> - `docs/acceptance/final-acceptance.md` — Final Acceptance Test Suite
> - `docs/acceptance/capability-coverage-map.md` — 验收能力映射
> - RFC-0001 — Experiment Specification
> - RFC-0002 — Plugin Interface + Adapter SDK
