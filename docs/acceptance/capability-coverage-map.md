# TraceOS Capability Coverage Map

> **目的**: 将 Final Acceptance Test Suite (AT-1 ~ AT-5) 映射到架构层，验证系统设计是否已覆盖全部验收能力。
>
> **原则**: 本文档不做实现，只做映射——确认"如果一切按计划实现，验收就能通过"。

---

## 0. 总映射矩阵

```
                       AT-1        AT-2        AT-3        AT-4        AT-5
                     Golden      无侵入     第二Adapter  AnalysisObj   30min可移植
                     Demo        证明        接入验证      信息增量      验证
──────────────────────────────────────────────────────────────────────────────
Experiment           ●           ●           ●           ●           ●
  Lifecycle                                                          
Event                ●           ○           ○           ○           ○
Artifact             ●           ○           ○           ●           ●
Analysis             ●           ○           ○           ●           ○
Adapter              ●           ●           ●           ○           ●
SSOT                 ●           ●           ●           ●           ●

● = 该架构层是此验收项的主要承载层
○ = 该架构层是此验收项的配合承载层
```

---

## 1. AT-1: Golden Demo 一键复现

### 验收描述
`experiment run configs/bottle.yaml` 一条命令完成 train + eval + report + analyze，无需人工干预。

### 架构层映射

| 架构层 | 承载内容 | 该层必须支持的能力 |
|--------|---------|------------------|
| **Experiment** | 实验生命周期编排 | 从 `CREATED` 到 `COMPLETED` 全自动流转，无需人工检查点 |
| **Event** | 生命周期状态追踪 | 每个阶段转换有 Event 记录，失败时有 `*_FAILED` 事件 |
| **Artifact** | 统一输出 | `outputs/<run-id>/` 自动创建，checkpoint/video/metrics/log/report 路径确定 |
| **Analysis** | 自动分析 | `analysis.json` 在 EvaluationCompleted 后自动触发生成 |
| **Adapter** | ABC 执行 | ABCTrainer/ABCEvaluator 通过 subprocess 调用原脚本，参数映射正确 |
| **SSOT** | 配置引用 | `bottle.yaml` 字段完全符合 RFC-0001，CLI 解析无误 |

### Sprint 依赖链

```
Sprint 0   RFC-0001 定义 Experiment Lifecycle + Config Spec
    ↓
Sprint 1   CLI 骨架: experiment run <config> 命令接收 YAML
    ↓
Sprint 2   ABC Adapter: experiment run 实际调用 ABC train.py + eval_policy.py
    ↓
Sprint 3   Artifact: outputs/<run-id>/ 自动创建 + Event Store 记录全流程
    ↓
Sprint 4   Report: report.html 自动生成
    ↓
Sprint 5   Analysis: analysis.json 自动生成
```

### 依赖关系

- Sprint 2 依赖 Sprint 1（CLI 才能调用 Adapter）
- Sprint 3 依赖 Sprint 2（有 Run 才有 Artifact）
- Sprint 4 依赖 Sprint 3（有 Artifact 才有 Report 数据源）
- Sprint 5 依赖 Sprint 3（有 EvaluationResult 才有 AnalysisObject）

### 风险点

- **最大风险**: Sprint 2 的 ParamMap 映射错误导致 CLI 参数无法正确传递给 ABC
- **缓解**: Sprint 2 第一周只做参数映射验证，对照 ABC README 中的命令逐条比对

---

## 2. AT-2: 无侵入证明

### 验收描述
`git diff G:\github\abc-robotics` 输出为空，TraceOS 未修改 ABC 任何一行算法代码。

### 架构层映射

| 架构层 | 承载内容 | 该层必须支持的能力 |
|--------|---------|------------------|
| **Adapter** | IO-only 边界 | ABCTrainer 只能通过 subprocess/CLI args 调用 ABC，不能 import 并修改 ABC 内部状态 |
| **SSOT** | 架构约束 | RFC-0001 定义 "Adapter is IO-only"——代码审查时以此为判定依据 |
| **Experiment** | 配置转换 | ExperimentSpec → ABC CLI args 的映射必须在 Adapter 内部完成，不修改 ABC 的 config.py |

### Sprint 依赖链

```
Sprint 0   RFC-0001 定义 Adapter Boundary（IO-only 原则）
    ↓
Sprint 2   ABC Adapter 实现——验证方式: git diff 为空
```

### 侵入判定矩阵

```
                         允许                           禁止
─────────────────────────────────────────────────────────────────
ABC abc_minimal/       import 其公开 API              import 后 monkey-patch
ABC train.py           subprocess.run(["python", ...])  修改 train.py 源码
ABC eval_policy.py     读取 outputs/summary.json       修改 eval 逻辑
ABC config.py          从外部传入 --batch-size 等       修改默认值或字段定义
```

### 风险点

- **最大风险**: `export_mcap.py` 的 import 路径依赖可能导致 TraceOS 需要修改 ABC 的 sys.path——这是灰色地带
- **缓解**: Sprint 2 设计阶段明确 subprocess 方案 vs import 方案的边界清单

---

## 3. AT-3: 第二个 Adapter 接入验证

### 验收描述
Mock Adapter（假数据 + 假训练 + 假评测）≤ 150 行代码完成端到端链路，接入新 Adapter 需修改 Engine 代码 0 行。

### 架构层映射

| 架构层 | 承载内容 | 该层必须支持的能力 |
|--------|---------|------------------|
| **Adapter** | Adapter SDK 接口 | DatasetAdapter / TrainerAdapter / EvaluatorAdapter 的 ABC 定义足够通用 |
| **Experiment** | 插件发现 | 通过 entry_points 或注册表发现新 Adapter，不需要修改 CLI 代码 |
| **SSOT** | 接口契约 | RFC-0002 定义 Adapter SDK 接口——Mock Adapter 作为接口的即时验证 |

### Sprint 依赖链

```
Sprint 1   Adapter SDK 5 个 ABC 接口定义完成
    ↓
Sprint 2   Mock Adapter 与 ABC Adapter 同步构建
    ↓
验证:      experiment run configs/mock_bottles.yaml 端到端通过
```

### Mock Adapter 必须覆盖的能力矩阵

| Adapter 接口 | Mock 实现 | 验证点 |
|-------------|----------|--------|
| DatasetAdapter.download() | 创建 5 个假 episode | 接口签名正确 |
| DatasetAdapter.info() | 返回假元数据 | 返回类型符合 Spec |
| TrainerAdapter.train() | sleep(5) + 创建假 checkpoint | 生命周期完整 |
| EvaluatorAdapter.evaluate() | 返回假 EvaluationResult | 输出符合 RFC-0001 |
| Analyzer.analyze() | 返回假 AnalysisObject | 输出符合 AnalysisObject Schema |

### 新 Adapter 接入的 Engine 修改量验证

```
操作                              应修改 Engine 代码行数
─────────────────────────────────────────────────────
添加一个新 DatasetAdapter          0
添加一个新 TrainerAdapter          0
添加一个新 EvaluatorAdapter        0
添加一个新 Analyzer                0
注册新 Adapter（entry_points）     1（pyproject.toml）
总计                               ≤ 2 行配置
```

---

## 4. AT-4: AnalysisObject 信息增量

### 验收描述
TraceOS 的 `analysis.json` 比 ABC 的 `summary.json` 多出：失败分类、能力向量、跨实验对比、改进建议。

### 架构层映射

| 架构层 | 承载内容 | 该层必须支持的能力 |
|--------|---------|------------------|
| **Analysis** | Analytics Engine | Analyzer 插件架构，CapabilityAnalyzer / FailureAnalyzer / ComparisonAnalyzer / RecommendationAnalyzer 各自独立 |
| **Artifact** | 数据源 | EvaluationResult（Sprint 3）作为 Analyzer 的唯一输入源 |
| **Experiment** | Capability Schema | `analysis.capability_schema: robotics` 决定使用哪个领域 Schema |
| **SSOT** | RFC-0005 | AnalysisObject Schema 是分析输出的唯一契约，所有 Analyzer 输出必须符合此 Schema |

### Sprint 依赖链

```
Sprint 0   RFC-0001 定义 Capability 抽象模型 + AnalysisSpec
    ↓
Sprint 3   Artifact 存储 EvaluationResult（分析的数据源）
    ↓
Sprint 4   Report 可用手写 AnalysisObject 渲染（验证 Schema 可用性）
    ↓
Sprint 5   Analytics Engine 自动生成 AnalysisObject
```

### 信息增量对照表（验收判定依据）

| 信息维度 | ABC summary.json | TraceOS analysis.json | 来源 Analyzer |
|---------|-----------------|----------------------|--------------|
| 成功率 | ✅ | ✅ | 直接映射 |
| 失败分类 | ❌ | ✅ grasp/placement/collision/timeout | FailureAnalyzer |
| 能力向量 | ❌ | ✅ precision/speed/robustness 等 | CapabilityAnalyzer |
| 跨实验对比 | ❌ | ✅ vs baseline 的 delta/delta_pct | ComparisonAnalyzer |
| 改进建议 | ❌ | ✅ 基于证据的优先级建议 | RecommendationAnalyzer |
| 趋势 | ❌ | ✅ 多 Run 的趋势序列 | TrendAnalyzer |

### 风险点

- **最大风险**: FailureAnalyzer 的失败分类依赖 video 内容分析，而目前只能从 trajectory 统计中推断。如果分类准确率过低，analysis.json 的可信度受损
- **缓解**: Sprint 5 初期明确 FailureAnalyzer 的输入要求——只依赖 trajectory 数据（位置/速度/力），不依赖 video 语义理解

---

## 5. AT-5: 30-Minute 可移植性

### 验收描述
从 `git clone` 到看到 `report.html` ≤ 30 分钟，无需 TraceOS 开发环境。

### 架构层映射

| 架构层 | 承载内容 | 该层必须支持的能力 |
|--------|---------|------------------|
| **Adapter** | 依赖声明 | `traceos[abc]` 自动安装 ABC 所需依赖，无需手动 pip install 一堆包 |
| **Artifact** | 缓存策略 | `prepare.py` 自动下载数据/checkpoint，无需手动管理文件路径 |
| **Experiment** | 配置自包含 | `bottle.yaml` 包含完整配置，不需要额外的 .env 或全局设置 |
| **SSOT** | README | README 中的 5 行命令必须在全新机器上可执行 |

### Sprint 依赖链

```
Sprint 1   pyproject.toml 定义 [abc] extra + pip install -e .
    ↓
Sprint 2   ABC Adapter 自动处理 prepare.py 数据下载
    ↓
Sprint 3   outputs/ 路径自动管理（ABC_CACHE 环境变量处理）
    ↓
Sprint 4   report.html 无外部依赖（离线可打开）
```

### 30-Minute 时间预算

```
步骤                                  目标时间    阻塞点
─────────────────────────────────────────────────────────
git clone traceos                     10s        网络
pip install -e .[abc]                 5min        PyTorch CUDA 版本下载
experiment run bottle.yaml            20min       数据下载(130MB) + 训练(跳过或minimal)
  ├─ prepare.py download              2min       网络
  ├─ train (or --dry-run)             15min       需 GPU
  ├─ evaluate                         2min       GPU
  └─ report + analyze                 1min       CPU
打开 outputs/<run-id>/report.html     10s        无
─────────────────────────────────────────────────────────
总计                                  25-30min
```

### 风险点

- **最大风险**: `pip install -e .[abc]` 的 PyTorch CUDA 版本与新机器 CUDA 版本不匹配
- **缓解**: `pyproject.toml` 中不 pin PyTorch 精确版本，使用兼容范围；README 提供 CPU-only fallback 方案

---

## 6. Capability Coverage 全局矩阵

### 系统架构层 → Acceptance Test 覆盖

```
架构层              AT-1    AT-2    AT-3    AT-4    AT-5    覆盖率
────────────────────────────────────────────────────────────
Experiment           ●       ●       ●       ●       ●      5/5
  Lifecycle          ●                                      1/5
  Config Spec        ●       ○               ○       ●      3/5
  Plugin Discovery           ○       ●       ○       ○      3/5
Event                ●       ○       ○       ○       ○      1/5
  Event Store        ●                                      1/5
  Event Emission     ●       ○       ○       ○       ○      1/5
Artifact             ●       ○       ○       ●       ●      3/5
  Standard Layout    ●                       ○       ●      2/5
  index.json         ●                               ●      2/5
Analysis             ●       ○       ○       ●       ○      2/5
  CapabilityVector   ●                       ●              2/5
  FailureTaxonomy    ●                       ●              2/5
  ComparisonData     ●                       ●              2/5
  Recommendation     ●                       ●              2/5
  Cross-domain                ○       ○       ●       ○      1/5
Adapter              ●       ●       ●       ○       ●      4/5
  ParamMap           ●       ●       ○               ●      3/5
  Mock Adapter               ○       ●                      1/5
  Entry Points                       ●               ●      2/5
SSOT                 ●       ●       ●       ●       ●      5/5
  RFC-0001            ●       ●       ●       ●       ●      5/5
  RFC-0002            ○       ○       ●       ○       ○      1/5
  RFC-0003            ●       ●       ○       ○       ○      2/5
  RFC-0004            ●       ○       ○       ○       ●      2/5
  RFC-0005            ●       ○       ○       ●       ○      2/5
```

### Sprint → Acceptance Test 依赖

```
Sprint        AT-1      AT-2      AT-3      AT-4      AT-5
─────────────────────────────────────────────────────────
Sprint 0      定义       定义       定义       定义       定义
Sprint 1      骨架                 SDK定义               pyproject
Sprint 2      实现       验证      Mock+ABC              依赖安装
Sprint 3      存储                          数据源       自动路径
Sprint 4      渲染                           验证Schema  离线报告
Sprint 5      生成                           自动生成

图例:
定义 = Sprint 定义此能力的设计标准
骨架 = Sprint 交付功能骨架（stub）
SDK定义 = Sprint 定义接口
实现 = Sprint 实现完整功能
Mock+ABC = Sprint 构建 Mock 和 ABC 两个 Adapter
存储 = Sprint 实现 Artifact 存储
数据源 = Sprint 提供 Analyzer 的输入数据
渲染 = Sprint 实现可视化
验证Schema = Sprint 用手写数据验证 Schema
生成 = Sprint 实现自动生成
验证 = Sprint 完成验收验证
pyproject = Sprint 定义包依赖
依赖安装 = Sprint 实现依赖自动安装
自动路径 = Sprint 实现路径自动管理
离线报告 = Sprint 实现离线可打开报告
```

---

## 7. Core vs Enhanced 分类

### Core Requirements（所有 5 个 AT 如果此项缺失则 FAIL）

| 能力 | 所属 AT | 所属 Sprint | 缺失后果 |
|------|---------|------------|---------|
| Experiment Lifecycle 全自动 | AT-1 | 0, 2 | 需要人工干预，不是"一键" |
| Adapter is IO-only | AT-2 | 0, 2 | 修改了上游代码，违背使命 |
| Adapter SDK 接口通用性 | AT-3 | 1, 2 | 第二个 Adapter 需要改 Engine |
| AnalysisObject Schema | AT-4 | 0, 5 | 输出和 ABC summary.json 无本质差异 |
| pip install 一键安装 | AT-5 | 1 | 无法 30 分钟内启动 |
| Golden Demo 不可破坏 | AT-1~5 | 全部 | 每次 Sprint 后失去验证锚点 |
| SSOT 唯一性 | AT-1~5 | 0 | 多头真相导致各模块输出不一致 |

### Enhanced Requirements（有则加分，无则不阻塞验收）

| 能力 | 所属 AT | 所属 Sprint | 价值 |
|------|---------|------------|------|
| CapabilitySchema 跨领域切换 | AT-4 | 5 | 验证 Capability 抽象模型的正确性 |
| TrendAnalyzer（多 Run 趋势） | AT-4 | 5 | 历史对比能力 |
| Event Stream 外部消费 | AT-1 | 3 | Dashboard/Agent 集成能力 |
| Adapter 脚手架模板 | AT-3 | 1 | 社区贡献体验 |
| HTML Report 自定义模板 | AT-4 | 4 | 报告个性化 |

---

## 8. 覆盖缺口分析

### 已覆盖（无缺口）

- Experiment Lifecycle → AT-1 全覆盖
- Adapter Boundary → AT-2 全覆盖
- Adapter SDK → AT-3 全覆盖
- AnalysisObject Schema → AT-4 全覆盖
- 可移植性 → AT-5 全覆盖

### 未覆盖但属于 Enhanced（不阻塞验收）

| 缺口 | 原因 | 归属 |
|------|------|------|
| 真机部署验证 | 当前仅仿真，真机依赖 ABC v2 发布 | Post-v1.0 |
| 多模型横向对比 UI | Sprint 5 前不做 Dashboard | Post-v1.0 |
| 社区 Adapter 审核流程 | 暂无社区贡献者 | Post-v1.0 |
| GPU-free 完整链路 | 训练仍需 GPU | Post-v1.0（当 ABC 支持 CPU 训练时） |

---

## 9. 结论

```
┌──────────────────────────────────────────────────────┐
│                                                      │
│   TraceOS 架构设计已覆盖全部 5 项 Final Acceptance    │
│   Test 所需的核心能力。                               │
│                                                      │
│   7 项 Core Requirements 全部有对应的 Sprint 交付。   │
│   5 项 Enhanced Requirements 已规划但非阻塞。         │
│   0 项 Core Gap。                                    │
│                                                      │
│   架构验证: PASS                                     │
│   可以进入 Sprint 0。                                │
│                                                      │
└──────────────────────────────────────────────────────┘
```

---

> **关联文档**:
> - `docs/gates/gate-0-signoff.md` — Gate 0 签字模板
> - `docs/acceptance/final-acceptance.md` — Final Acceptance Test Suite
> - RFC-0001 ~ RFC-0005 — 各层规范
