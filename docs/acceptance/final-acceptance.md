# TraceOS — Final Acceptance Test Suite v1.0

> **目的**: 定义 TraceOS v1.0 的最终验收标准。不是 Sprint DoD——DoD 验证每一步做完了没。Final Acceptance 验证 TraceOS 是否兑现了它的承诺：**把 Experiment 变成标准化资产。**

---

## Acceptance Test 1: Golden Demo 一键复现

**验证**: TraceOS 是否真正实现了"一个命令完成全流程"。

### 验收命令

```bash
pip install traceos[abc]
experiment run configs/bottle.yaml
```

### 判定标准

| # | 检查项 | 通过条件 |
|---|--------|---------|
| 1.1 | 命令返回 0 | 无需人工干预任何步骤 |
| 1.2 | `outputs/<run-id>/` 存在 | 标准目录结构完整 |
| 1.3 | `outputs/<run-id>/report.html` 存在 | 浏览器打开可见完整报告 |
| 1.4 | `outputs/<run-id>/analysis.json` 存在 | 符合 RFC-0005 AnalysisObject Schema |
| 1.5 | `outputs/<run-id>/summary.json` 存在 | success_rate > 0 |
| 1.6 | Event 记录完整 | `outputs/<run-id>/events.jsonl` 包含从 CREATED 到 COMPLETED 的所有事件 |
| 1.7 | 无人工文件操作 | 不需要手动移动 checkpoint、重命名 video、创建目录 |

**判定**: 7/7 PASS → AT-1 PASS。任一项 FAIL → AT-1 FAIL。

---

## Acceptance Test 2: 无侵入证明

**验证**: TraceOS 是否真正做到了"不改上游一行算法代码"。

### 验收命令

```bash
cd G:\github\abc-robotics
git diff --stat HEAD
```

### 判定标准

| 结果 | 判定 |
|------|------|
| `git diff` 输出为空 | ✅ PASS |
| 有 diff，仅限 `traceos/` 目录（TraceOS 自己的文件在 ABC 仓库内） | ⚠️ REVIEW — 检查是否必要，是否可移到独立仓库 |
| `abc_minimal/` 内有任何 diff | ❌ FAIL — TraceOS 修改了上游算法代码 |
| `train.py` / `eval_policy.py` 有 diff | ❌ FAIL — 核心入口被修改 |

### 侵入判定矩阵

```
操作                             允许    禁止
─────────────────────────────────────────────────
import abc_minimal 公开 API       ✅
subprocess.run(["python", ...])   ✅
修改 abc_minimal/dit.py                  ❌
修改 abc_minimal/config.py               ❌
修改 abc_minimal/train_loop.py           ❌
修改 train.py 入口                       ❌
修改 eval_policy.py 入口                 ❌
monkey-patch ABC 内部状态                 ❌
在 ABC 的 sys.path 做 hack               ❌
```

**判定**: git diff 为空 → AT-2 PASS。任何算法代码修改 → AT-2 FAIL。

---

## Acceptance Test 3: 第二个 Adapter 接入验证

**验证**: Adapter SDK 接口是否真正通用——不依赖 ABC 的具体实现。

### 验收命令

```bash
experiment run configs/mock_bottles.yaml
```

### 判定标准

| # | 检查项 | 通过条件 |
|---|--------|---------|
| 3.1 | Mock Adapter 代码量 | ≤ 150 行 Python |
| 3.2 | `experiment run configs/mock_bottles.yaml` | 返回 0，完整链路跑通 |
| 3.3 | 接入新 Adapter 需修改的 Engine 代码 | 0 行（仅需 pyproject.toml entry_points 注册） |
| 3.4 | Mock Adapter 输出 | 符合与 ABC Adapter 相同的 Artifact 结构 |
| 3.5 | Mock Adapter Event | 与 ABC Adapter 产生相同类型的 Event（仅 payload 不同） |

### Mock Adapter 必须实现的接口

| 接口 | Mock 行为 | 验证点 |
|------|----------|--------|
| DatasetAdapter.download() | 创建 5 个假 episode | 接口签名正确 |
| DatasetAdapter.info() | 返回假元数据 | 返回类型符合 RFC-0001 |
| TrainerAdapter.train() | sleep(5) → 创建假 checkpoint | 生命周期完整 |
| EvaluatorAdapter.evaluate() | 返回假 EvaluationResult | 输出符合 RFC-0001 |
| Analyzer.analyze() | 返回假 AnalysisObject | 输出符合 RFC-0005 |

**判定**: 5/5 PASS + Engine 修改 0 行 → AT-3 PASS。

---

## Acceptance Test 4: AnalysisObject 信息增量

**验证**: TraceOS 的输出不是 ABC summary.json 的美化版——它提供了真正的新信息。

### 验收操作

对比两个文件的信息维度：

```bash
# ABC 原生输出
cat G:\github\abc-robotics\outputs\sim_eval_put_bottles\summary.json

# TraceOS 输出
cat outputs/<run-id>/analysis.json
```

### 信息增量判定矩阵

| 信息维度 | ABC summary.json | TraceOS analysis.json | 判定 |
|---------|-----------------|----------------------|------|
| 成功率（success_rate） | ✅ | ✅ | 基础 |
| 部分成功率（partial_success） | ❌ | ✅ | 增量 |
| 失败分类（grasp/placement/collision/timeout） | ❌ | ✅ | 增量 |
| 能力向量（precision/speed/robustness） | ❌ | ✅ | 增量 |
| 跨实验对比（vs baseline, delta%） | ❌ | ✅ | 增量 |
| 改进建议（基于证据的优先级建议） | ❌ | ✅ | 增量 |
| 趋势（多 Run 序列） | ❌ | ✅ | 增量 |

### 判定

| 结果 | 判定 |
|------|------|
| AnalysisObject 包含 ≥ 3 项 ABC summary.json 没有的信息维度 | ✅ PASS |
| AnalysisObject 包含 1-2 项增量 | ⚠️ CONDITIONAL — 审视增量价值 |
| AnalysisObject 与 ABC summary.json 信息维度相同 | ❌ FAIL — TraceOS 没有提供增量价值 |

**判定**: ≥ 3 项增量 → AT-4 PASS。

---

## Acceptance Test 5: 30-Minute 可移植性

**验证**: TraceOS 可以在全新机器上 30 分钟内从零到看到 report.html。

### 验收操作

找一台**没有 TraceOS 开发环境**的机器，计时：

```bash
git clone https://github.com/.../traceos.git
cd traceos
pip install -e .[abc]
experiment run configs/bottle.yaml
```

### 时间预算

| 步骤 | 目标时间 | 最大值 |
|------|---------|--------|
| git clone | 10s | 30s |
| pip install | 5min | 10min |
| experiment run（含数据下载+训练+评测+报告+分析） | 20min | 25min |
| 打开 report.html | 10s | 30s |
| **总计** | **25min** | **30min** |

### 判定

| 时间 | 判定 |
|------|------|
| ≤ 30 分钟 | ✅ PASS |
| 30-45 分钟 | ⚠️ CONDITIONAL — 须优化 README 或依赖 |
| > 45 分钟 | ❌ FAIL |

**判定**: ≤ 30min → AT-5 PASS。

---

## Final Acceptance Sign-off

```
Project:    TraceOS v1.0
Date:       ________

───────────────────────────────────────────────────────
AT-1: Golden Demo 一键复现          [ ] PASS / [ ] FAIL
AT-2: 无侵入证明 (git diff 为空)     [ ] PASS / [ ] FAIL
AT-3: Mock Adapter 端到端          [ ] PASS / [ ] FAIL
AT-4: AnalysisObject 信息增量       [ ] PASS / [ ] FAIL
AT-5: 30-Minute 可移植性            [ ] PASS / [ ] FAIL
───────────────────────────────────────────────────────

FINAL VERDICT:

[ ] ACCEPTED — TraceOS v1.0 验收通过
    条件: 5/5 AT PASS

[ ] CONDITIONAL ACCEPT — 附带条件通过
    未通过项: AT-___
    条件: ___________
    限期: ___________

[ ] REJECTED — 验收未通过
    未通过项: AT-___ / AT-___
    修复后可重新提交验收

───────────────────────────────────────────────────────
Reviewer:     __________________
Signature:    __________________
Date:         __________________
```

---

> **关联文档**:
> - `docs/acceptance/capability-coverage-map.md` — 验收能力到架构层的映射
> - `docs/gates/gate-0-signoff.md` — Gate 0 签字模板
> - `docs/gates/sprint-2-ssgs.md` — Sprint 2 System Stability Gate Spec
