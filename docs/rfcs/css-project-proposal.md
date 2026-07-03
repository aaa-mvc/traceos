# CSS 项目立项报告

> **项目名称**: CSS (Capability Schema Standard)
> **一句话定位**: CSS does not replace world model benchmarks. It gives them a shared language.
> **报告日期**: 2026-07-01
> **状态**: 立项完成，待启动 v0.1 实施

---

## 一、起源与原始资产

### 1.1 触发点

2026 年 6 月 29 日，用户发起对 MMBench2 论文仓库的七层深度评估：

- **仓库**: [nicklashansen/mmbench2](https://github.com/nicklashansen/mmbench2) (GitHub)
- **论文**: *Hallucination in World Models is Predictable and Preventable* (arXiv:2606.27326v1, 2026-06-25)
- **作者**: Nicklas Hansen & Xiaolong Wang (UC San Diego)
- **评估方法**: 七层深度评估 SOP v2.1（L1 表面信号 → L7 商业化距离）

### 1.2 原始资产识别

MMBench2 评估得分 **77/100**（SOP 加权），核心可提取资产：

| 资产 | 独立可运行 | 二次开发价值 | 说明 |
|------|-----------|-------------|------|
| 幻觉预测器 `uncertainty.py` | 🟡 需 model.py | ⭐⭐⭐ 最高 | u_r / u_f / u_s 三信号，178 行，接口清晰 |
| MMBench2 数据集 | ✅ (114GB on HF) | ⭐⭐⭐ | 65,600 轨迹 / 210 任务 / 10 域 / 427 小时 |
| 交互式 Demo | ✅ (仅需 4GB GPU) | ⭐⭐ | 浏览器操控 world model rollout |
| Dreamer4 模型代码 | 🟡 需 8×H100 | ⭐⭐ | 350M 参数，两阶段训练管线 |
| 预训练 Checkpoint (3 变体) | ✅ (HF) | ⭐⭐ | base / coverage_aware / combined |

### 1.3 评估关键发现

- ✅ **论文-代码零时差对齐**：6/6 核心声明在代码中均有完整实现
- 🟡 **极新**：仅 4 天历史，2 次 commit，零测试，零 CI
- 🟡 **训练成本极端**：8×H100 + >512GB RAM + 8TB 磁盘
- 🟢 **MIT 许可证**：无法律风险

---

## 二、过程沟通中的关键升级节点

### 阶段 1：从"论文复现"到"资产提取"（第一轮转向）

**用户核心判断**：

> MMBench2 不应该被当作"需要复现的论文"，而应该是"新插件生态的入口"。

**提出的产品形态**：
- **World Model Reliability Stack**（世界模型可靠性栈）
- 定位不是 benchmark，而是 **Reliability SDK + TraceOS Plugin + HTML Report Generator + Adapter Framework**
- 核心优势：不需要复现训练（8×H100），直接复用预训练 checkpoint + 数据集 + 幻觉预测逻辑

**关键决策**：跳过 Training，只做 Evaluation → Analysis → Report。

---

### 阶段 2：从"写代码"到"定抽象"（架构哲学升级）

**用户核心判断**：

> 真正应该先写的不是 predictors.py，而是 API 和抽象层。
> 第一天就开始搬代码，最后 API 被原论文绑死。

**重新定义的开发顺序**：

```
旧顺序（错误）: predictors.py → Metric → Capability → Report
新顺序（正确）: WorldModel ABC → Capability Schema → Metric Interface → Predictor Interface → Report
```

**核心洞察**：一等公民是 **Capability**，不是 Predictor。如果 Capability 是稳定层，上层和下层都可以独立演化。

**产出**：RFC-0006 (World Model Reliability Stack)，后升级为四份独立 RFC 的规划。

---

### 阶段 3：从"架构设计"到"协议定义"（CTS 诞生）

**用户核心判断**：

> 你现在不是在定义架构，是在定义 "World Model 的 PromQL"。
> Capability Schema YAML 不是配置文件，而是查询语言的语义核心。

**提出的系统类比**：

| 系统 | 核心抽象 |
|------|---------|
| Prometheus | metric + label |
| SQL | relational schema |
| LLVM | IR |
| **CSS** | **Capability Schema** |

**提出三位一体标准 CTS**：Schema（语义） + Query（查询） + Renderer（展示）

**关键升级**：项目从"工具"升格为"标准提案"。

---

### 阶段 4：从 CTS 到 CSS（标准命名定型）

**用户核心判断**：

> "Triple" 描述的是当前实现，不是第一性原理。
> 真正稳定的不是 Triple，而是 Capability 本身。

**最终命名**：CSS — **Capability Schema Standard**

**理由**：
- Capability 是唯一稳定层
- Schema 是唯一真相源
- Query / Renderer / Validator 都是围绕 Schema 长出来的

**一句话定位**（贯穿全项目）：

> CSS does not replace world model benchmarks. It gives them a shared language.

**类比链**：HTML 之于浏览器 / SQL 之于数据库 / HTTP 之于网站 / **CSS 之于 World Model Benchmark**

---

### 阶段 5：宪法确立（三条不可变公理）

| # | 宪法 | 含义 |
|---|------|------|
| **1** | Capability is the only stable abstraction | 代码会变，Capability 定义不能变 |
| **2** | Metrics do not define Capability. They only witness it. | `observed_by` 是绑定，不是定义 |
| **3** | Models are replaceable. Capability is not. | 任何实现 WorldModel ABC 的模型都通过同一个 CapabilityQuery |

**关键设计**：宪法是验证体系的根基。项目正确 ≠ 功能正常通过测试。项目正确 = 三条宪法没有被违反。

---

### 阶段 6：用户分层与传播策略（战略聚焦）

**用户核心判断**：

> CSS 的前 10 个用户 ≠ CSS 的前 10 个传播者。

**最终用户分层**（按"谁能帮你把 CSS 变成标准"排序）：

| 优先级 | 用户类型 | 角色 | 获取方式 |
|--------|---------|------|---------|
| **1** | 世界模型研究者 | 天然用户 — 痛点直接 | Workshop short paper |
| **2** | Benchmark 作者 | **标准传播者** — 他们引用你的定义 = CSS 成为标准 | 在新 benchmark 论文下主动联系 |
| **3** | 机器人/自动驾驶团队 | 验证者 — 证明生产价值 | 技术社区发帖 |
| **4** | AI Eval Infra 团队 | 未来消费者 — 需要 OpenAPI/JSON Schema | 等前三类用户带回的需求 |

**关键洞察**：标准不是靠自己宣布的。标准是**别人开始引用你的定义**。十个 benchmark 作者在论文里写 "temporal_stability defined following CSS" = CSS 成为事实标准。

---

### 阶段 7：Scope 防御线（CSS 不该是什么）

**用户核心判断**：

> CSS 的边界只有一句话：CSS 负责定义、观测和表达 World Model Capability，不负责训练、排名、部署或优化模型。

| 场景 | 裁决 | 原因 |
|------|------|------|
| Leaderboard / 排行榜 | ❌ 不做 | Benchmark 身份回归 |
| Training Recipe / Model Card | ❌ 不做 | 可复现性审计，不是语义标准 |
| AI Safety 评估 | ⚠️ 独立 Domain | 不进 World Model Core |
| LLM 评估 | ❌ 不做 | 保持 World Model 聚焦 |
| 自动微调服务 | ❌ 不做 | 产品公司身份 |

---

### 阶段 8：Charter 确立（治理与规则）

**十个核心问题全部裁决完毕**：

| 问题 | 裁决 |
|------|------|
| CSS 是谁的？ | Spec 与 Reference Implementation **分离为两个 repo** |
| CSS 是否独立？ | **独立项目**，TraceOS 是消费者，CSS 不依赖 TraceOS |
| Capability 如何演进？ | 追加不升版；语义变化 = 新版本号 + 报告标注 |
| 新 Capability 准入门槛？ | **至少两个不同架构验证 + 一个外部团队采用** |
| 靠什么活？ | 社区治理 + 商业服务。CSS 本身是公共品 |
| Spec 放什么？ | 语义定义 + 数学公式。不放归一化算法和代码 |
| 什么时候 v1.0？ | ≥2 个 Adapter + ≥1 个外部团队。此前标 **v0.x (Experimental Draft)** |
| 谁有资格说遵守 CSS？ | 通过 **Conformance Test** = CSS Conformant |
| 如何治理？ | v0.x = BDFL / v1.0 = 2人 Editorial Board / 成熟期 = 基金会 |
| CSS 不该是什么？ | 见上表 Scope 防御线 |

**产出**：[CSS Charter v0.1](css-charter.md)

---

## 三、项目定义

### 3.1 三个实体与边界

```
┌──────────────────────────────────────────────┐
│               CSS Spec (开放标准)              │
│   Capability YAML + 数学定义 + Conformance     │
│   License: CC BY 4.0                          │
│   Repo: css-spec/                             │
└──────────────────┬───────────────────────────┘
                   │ 符合
                   ▼
┌──────────────────────────────────────────────┐
│         wm_reliability (参考实现)              │
│   Python 实现: Metric / Predictor / Adapter    │
│   License: MIT                                │
│   Repo: wm_reliability/                       │
└──────────────────┬───────────────────────────┘
                   │ 调用
                   ▼
┌──────────────────────────────────────────────┐
│          TraceOS (消费者平台)                  │
│   基于 CSS 的 experiment → report pipeline    │
│   Repo: traceos/                              │
└──────────────────────────────────────────────┘
```

- **CSS Spec**：定义 "temporal_stability 是什么"，以及为什么 ΔPSNR 能观测到它
- **wm_reliability**：证明 "这个定义可以被实现"，提供 Reference Implementation + Conformance Test
- **TraceOS**：消费 CSS 输出（`experiment run wm_reliability.yaml → report.html`），但不拥有 CSS

### 3.2 MVP (v0.1) 范围

| 维度 | 数量 | 具体内容 |
|------|------|---------|
| Capability | **1** | `temporal_stability` |
| Adapter | **1** | Dreamer4 (MMBench2 combined checkpoint) |
| Observer 路径 | **2** | Metric 路径 (ΔPSNR, ground-truth) + Predictor 路径 (flow_instability, no-GT) |
| Report 视图 | **1** | Unified Radar + Timeline |
| Query 方式 | **1** | Python fluent API（v0.1 不做 DSL parser） |

### 3.3 宪法验证三层

| 层级 | 检验内容 | 方法 |
|------|---------|------|
| **L1-α** | 宪法违反静态分析 | `grep` 检查 capability/ 目录下 0 次出现 model 名称 |
| **L1-β** | 模型无关性实证 | MockWorldModel（64×64, dim=16）传入管道不崩溃 |
| **L2-α** | 数值一致性 | Dreamer4 的 ΔPSNR 与论文 Table 2 在 ±20% 范围内 |
| **L2-β** | Report 结构完整性 | HTML 含 score + timeline + recommendation |

### 3.4 哨兵测试（永久性防退化）

```python
def test_no_benchmark_regression():
    """永久保留。任何人把 model-specific 逻辑放进 capability 层时，此测试失败。"""
    for cap in CapabilityRegistry.list_all():
        assert "dreamer4" not in cap.source_yaml.lower()
        assert "cosmos" not in cap.source_yaml.lower()
        assert not hasattr(cap, 'compute')  # Capability 不持有计算方法
```

---

## 四、完成步骤

### Phase 0：立项（已完成 ✅）

- [x] 原始资产评估（MMBench2 七层评估）
- [x] 战略方向对齐（论文复现 → 资产提取 → 标准提案）
- [x] 架构哲学确认（一等公民 = Capability，不是 Predictor）
- [x] 项目命名与定位（CSS: Capability Schema Standard）
- [x] 三条宪法确立
- [x] 用户分层与传播策略
- [x] Scope 防御线
- [x] 十个治理问题裁决
- [x] CSS Charter v0.1 成文

### Phase 1：CSS Spec — 第一条物理公理（待启动）

**目标**：`temporal_stability.yaml` 成为 CSS Spec repo 的第一个文件。

**产出**：
- [ ] `css-spec/` repo 创建
- [ ] `capabilities/temporal_stability.yaml` — 唯一定义文件
- [ ] `GOVERNANCE.md` — 治理结构
- [ ] `README.md`（首句：*CSS does not replace world model benchmarks. It gives them a shared language.*）

**完成标准**：
- YAML 可被 YAML parser 解析
- 文件中 0 处出现任何模型名称（dreamer4/cosmos/genie）
- 文件中 0 处出现任何数据集名称（mmbench2 等）
- `observed_by` 是声明式绑定（metric/predictor 名称），不是计算逻辑

### Phase 2：wm_reliability — 参考实现（待启动）

**目标**：证明 temporal_stability 是可观测、可计算、可呈现的。

**产出**：
```
wm_reliability/
├── capability/schema.py       # SSOT Object Model (Capability, Score, Evidence)
├── adapter/
│   ├── base.py               # WorldModel ABC (encode/decode/step)
│   └── dreamer4.py           # First adapter — MMBench2 checkpoint wrapper
├── observer/
│   ├── metric.py             # ΔPSNR Metric
│   └── predictor.py          # FlowInstability Predictor
├── query/api.py              # CapabilityQuery fluent API
├── render/report.py          # HTML: radar + timeline
└── tests/
    ├── test_e2e.py           # End-to-end pipeline
    ├── test_constitution.py  # Sentinel test (permanent)
    └── test_conformance.py   # Conformance test suite
```

**完成标准**：
- Dreamer4 adapter → temporal_stability Capability → Query API → HTML report 全链路可运行
- MockWorldModel 传入管道不崩溃（宪法通过）
- Sentinel test 通过
- 生成的 HTML 在浏览器中自包含打开

### Phase 3：Conformance Test（v1.0 前置条件）

**目标**：定义"什么算 CSS Conformant"的可执行标准。

**产出**：
- [ ] `css-spec/conformance/test_temporal_stability.py`
- [ ] Reference dataset（MMBench2 val partition 的极小 subset，~1GB）

### Phase 4：第二个 Adapter（v1.0 Gate 1）

**目标**：证明模型无关性（宪法第 3 条）。

**候选**：Cosmos-CV8x8x8（NVIDIA）或 Wan 2.1 VAE

**完成标准**：
- 第二个 WorldModel adapter ≤ 200 行
- 同一个 temporal_stability Capability 在两个模型上产生可比较的 Score
- Capability 层零改动

### Phase 5：第一个外部团队采用（v1.0 Gate 2）

**目标**：证明社区认可。

**验证方式**：一个非作者团队的 benchmark 论文或开源项目中出现 "temporal_stability defined following CSS" 的引用。

### Phase 6：v1.0 发布

**条件同时满足时触发**：
- ≥ 2 个 World Model adapter 验证通过
- ≥ 1 个外部团队采用 CSS
- 2 人 Editorial Board 成立
- 继承计划定义

---

## 五、预计的完成结果与最终检验标准

### 5.1 最终交付物

| 交付物 | 形态 | 受众 |
|--------|------|------|
| **CSS Spec** | GitHub repo (`css-spec/`)，含 Capability YAML + 数学定义 + Conformance Test | 任何想遵循 CSS 的 World Model 团队 |
| **wm_reliability** | PyPI 包 (`pip install wm-reliability`)，MIT 许可证 | Python 用户；TraceOS 的依赖 |
| **Reference Report** | 自包含 HTML 文件（Dreamer4 on MMBench2），无需 server 打开 | 潜在用户了解 CSS 输出长什么样 |
| **CSS Charter** | `css-spec/GOVERNANCE.md` + `css-spec/CHARTER.md` | 社区贡献者了解规则 |

### 5.2 最终检验标准（按优先级）

#### 宪法检验（不可谈判）

```
L1-α: grep -r "dreamer4\|cosmos\|genie" css-spec/capabilities/ → 0 matches
L1-β: MockWorldModel(64×64, dim=16).pipe(CapabilityQuery) → 不崩溃
Sentinel: test_no_benchmark_regression → PASS (permanent)
```

#### 功能检验

```
E2E: Dreamer4 → CapabilityQuery("temporal_stability") → HTML report → 浏览器可打开
Conformance: test_temporal_stability.py → PASS (Reference Implementation 也必须通过)
数值: Dreamer4 ΔPSNR 与论文 Table 2 趋势一致（±20% 容忍度）
```

#### 社区检验（v1.0 Gate）

```
Adapter 数 ≥ 2（不同架构）
外部团队引用 ≥ 1（论文/项目中出现 "following CSS"）
Editorial Board ≥ 2 人
```

### 5.3 成功定义

**项目成功 ≠ 代码量多或 stars 多**。

CSS 成功的唯一定义：

> **一个非本项目作者的 benchmark 论文中，出现了 "We report temporal_stability following the Capability Schema Standard (CSS)."**

这一句话出现的那一刻，CSS 从"你的开源项目"变成了"社区的语言"。即使他们一行代码都没用 `wm_reliability`，只要他们采纳了 CSS 的 Capability 定义和输出格式，项目就已经完成了它的使命。

---

## 六、推送 GitHub 的最终形态

### 6.1 仓库结构（两个独立 repo）

```
# 仓库 1: css-spec (开放标准, CC BY 4.0)
css-spec/
├── README.md                      # 首句: CSS does not replace world model
│                                  #       benchmarks. It gives them a shared language.
├── CHARTER.md                     # 本项目文件
├── GOVERNANCE.md                  # 治理规则 + 宪法
├── CHANGELOG.md
├── capabilities/
│   └── temporal_stability.yaml    # ← 第一条物理公理
├── conformance/
│   ├── README.md                  # 如何获得 CSS Conformant 认证
│   └── test_temporal_stability.py
└── rfcs/
    └── css-charter.md             # 立项过程完整记录

# 仓库 2: wm_reliability (参考实现, MIT)
wm_reliability/
├── README.md                      # "Reference Implementation of CSS"
├── pyproject.toml                 # pip install wm-reliability
├── src/wm_reliability/
│   ├── capability/
│   │   ├── __init__.py
│   │   └── schema.py              # Capability, Score, Evidence (Python SSOT)
│   ├── adapter/
│   │   ├── __init__.py
│   │   ├── base.py                # WorldModel ABC (encode/decode/step)
│   │   └── dreamer4.py            # MMBench2 checkpoint wrapper
│   ├── observer/
│   │   ├── __init__.py
│   │   ├── metric.py              # Metric ABC + ΔPSNR
│   │   └── predictor.py           # Predictor ABC + FlowInstability
│   ├── query/
│   │   ├── __init__.py
│   │   └── api.py                 # CapabilityQuery fluent API
│   └── render/
│       ├── __init__.py
│       └── report.py              # HTML radar + timeline
├── tests/
│   ├── test_e2e.py                # Dreamer4 全链路测试
│   ├── test_constitution.py       # 宪法哨兵测试（永久）
│   └── test_conformance.py        # Conformance test（与 css-spec 同步）
└── examples/
    └── dreamer4_reliability.py    # 10 行代码演示
```

### 6.2 README.md 结构（css-spec）

```markdown
# CSS: Capability Schema Standard

> CSS does not replace world model benchmarks.
> It gives them a shared language.

## What is CSS?

CSS defines a **standard way to describe, observe, and report**
the capabilities of generative world models.

### This is not a benchmark
...

### One Capability, One File
temporal_stability.yaml →
  - What it means
  - What metrics observe it
  - What predictors estimate it
  - How to report it

### Model-Independent
Dreamer4 / Cosmos / Genie → same Capability definition,
different adapters.

## Quick Start
...

## Governance
...

## Conformance
...

## License
CSS Spec: CC BY 4.0
Conformance tests: MIT
```

### 6.3 发布策略

| 阶段 | 动作 | 渠道 |
|------|------|------|
| **v0.1 发布** | css-spec + wm_reliability 同时 push GitHub | GitHub + PyPI |
| **首次对外** | Workshop short paper（标题: "Temporal Stability: A Semantic Standard for World Model Reliability"） | 学术会议 |
| **第一个外部用户** | 主动联系新的 benchmark 作者，提供 50 行 adapter | GitHub Issue / Email |
| **v1.0 发布** | Conformance Test 完成 + Editorial Board 成立 + 外部采用 | 所有渠道同步 |

---

## 附录：关键文件索引

| 文件 | 位置 | 内容 |
|------|------|------|
| MMBench2 七层评估 | `G:\github\MMBench2\EVALUATION.md` | 原始资产完整评估 |
| RFC-0006 (第一版) | `G:\github\traceos\docs\rfcs\rfc-0006-world-model-reliability.md` | World Model Reliability Stack 初版设计 |
| CSS Charter v0.1 | `G:\github\traceos\docs\rfcs\css-charter.md` | 治理、宪法、范围、十问十答 |

---

> *CSS does not belong to any single model or any single paper. It defines a shared language for discussing world model reliability.*
