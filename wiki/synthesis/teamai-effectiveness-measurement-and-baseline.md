---
title: "TeamAI 组织提效量化与多角色基线建立指南"
type: synthesis
description: "基于 teamai-cli v0.22.0 原生遥测、Scorer 与 Benchmark 双臂能力，构建面向产品/研发/测试三角色的组织提效量化体系与基线（Baseline）建立模式。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - architecture/measurement
  - architecture/synthesis
  - depth/l2-operations
  - diataxis/explanation
status: stable
sources:
  - id: teamai-benchmarks
    resource: "/raw/teamai-guide-benchmarks.md"
    title: "TeamAI Benchmarks Guide (zh-CN)"
  - id: teamai-dashboard
    resource: "/raw/teamai-guide-dashboard.md"
    title: "TeamAI Dashboard Guide (zh-CN)"
  - id: teamai-reporting
    resource: "/raw/teamai-guide-reporting.md"
    title: "TeamAI Reporting Guide (zh-CN)"
  - id: teamai-scorers
    resource: "/raw/teamai-guide-scorers.md"
    title: "TeamAI Scorers Guide (zh-CN)"
  - id: teamai-distribution
    resource: "/raw/teamai-guide-distribution.md"
    title: "TeamAI Distribution Guide (zh-CN)"
  - id: teamai-self-improvement
    resource: "/raw/teamai-guide-self-improvement.md"
    title: "TeamAI Self-Improvement Guide (zh-CN)"
  - id: teamai-knowledge
    resource: "/raw/teamai-guide-knowledge.md"
    title: "TeamAI Team Context Guide (zh-CN)"
  - id: design-team-intelligence
    resource: "/raw/teamai-design-team-intelligence-platform.md"
    title: "Team Intelligence Platform Design"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T07:45:00Z" }
aliases:
  - "TeamAI Effectiveness & Baseline Guide"
x-kc-extends:
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
  - "/wiki/concepts/layered-distribution-and-scopes.md"
  - "/wiki/concepts/git-native-memory-and-recall.md"
x-kc-complements:
  - "/wiki/synthesis/teamai-architecture-synthesis.md"
  - "/wiki/patterns/teamai-vs-okf-vault-boundaries.md"
---

# 🔬 TeamAI 组织提效量化与多角色基线建立指南

## TL;DR
- **三层归因漏斗**：组织提效度量必须拆分为 **L1 过程与采纳（TeamAI 原生）** → **L2 受控任务因果对照（TeamAI Benchmark 双臂原生）** → **L3 端到端业务交付结果（外部产研平台回溯，非 CLI 内置）**，避免陷入"只看 Skill 调用次数"的虚荣指标陷阱。[^teamai-reporting][^teamai-benchmarks]
- **基建就绪后的三轨基线打法**：即便未提前埋点，仍可通过 **离线 `team: [none, pulled]` 双臂基线（`teamai-sessions-to-tasks` 批量构造任务）** + **T-4~8 周历史交付分桶回溯** + **静默期 / Pilot 灰度对照**，在 1–2 周内建立经得起复核的 T0 基线。[^teamai-benchmarks][^teamai-distribution]
- **产/研/测角色正交隔离**：利用 `manifest/roles.yaml` + `manifest/members.yaml` 隔离 `pm`、`dev`、`qa` 的技能、评分器与基准套件，并在 `teamai dashboard` 对比离线 Benchmark 与生产中同角色评分器通过率。[^teamai-distribution][^teamai-dashboard][^teamai-scorers]
- **六项统计与工程防线**：警惕多工具观测与 `verified` 隔离差异、度量期内冻结 Rubric 哈希、强制终端人工标注校准 Judge-Human 一致率、防范 `tracked_changes` 拒收、`not separated` 统计不强下结论，并严禁建立个人调用排行榜。[^teamai-scorers][^teamai-benchmarks][^design-team-intelligence]

## 全景架构图（Mermaid）

```mermaid
flowchart TB
    subgraph L1["L1: TeamAI 原生过程遥测 (teamai-reports 孤儿分支)"]
        U["usage.jsonl · 健康分 (0~100)<br/>teamai-routing (precision/recall)"]
        R["Recall 双重采纳率 r + j*(1-r)<br/>人类干预 (interrupt/toolReject/correction)"]
        O["Session Outcomes (idle=6h / drain)<br/>commit · pr · learning · none"]
    end

    subgraph L2["L2: TeamAI 原生因果对照 (CI Sandbox)"]
        T["teamai-sessions-to-tasks (S/M/L/XL)<br/>+ 黄金历史任务 SUITE.yaml"]
        B["matrix: team:[none, pulled] / without / role / recall<br/>Pass rate (95% 区间) · Cost per passed trial"]
        C["calibration 假阳性校准<br/>+ Judge-Human 一致率 (invoke: deny 人工标)"]
    end

    subgraph L3["L3: 外部产研交付基线 (非 CLI 内置 · 外部平台拉取)"]
        EXT["Git 平台 · 需求/工单系统 · 缺陷库 · CI 流水线<br/>按复杂度分桶 (Median / P75)"]
    end

    L1 -->|"验证资产真实用起来且方向正确"| L2
    L2 -->|"证明相同任务引入 Harness 后更快更准"| ROI["4 周 ROI 复盘账单<br/>(质量增益 + 周期缩短 - Token/维护成本)"]
    L3 -->|"印证业务端到端交付真实改善"| ROI
    L2 -.->|"self-improvement PR 持续固化回归集"| L1
```

## 跨域对照与边界审计

### 1. 认识论边界声明（上游原生能力 vs. 外部组织扩展模式）

本综合文档严格区分 **`teamai-cli v0.22.0` 原生能力** 与 **组织级外部度量扩展模式**，供下游私有知识卷在做联邦检索时准确引用，避免将外部流程误认为 CLI 内置功能：

| 层次 | 事实归属 | 数据来源与机制 | 典型问题回答 |
| :--- | :--- | :--- | :--- |
| **L1 过程与采纳层** | **TeamAI 原生内置** | `teamai pull` 上报至 `teamai-reports`，经 `teamai digest` 与 `teamai dashboard` 聚合[^teamai-reporting][^teamai-dashboard] | 团队是否真在用？技能路由准不准？Recall 知识采纳率、纠偏率与会话产出率是否在变好？ |
| **L2 受控因果对照层** | **TeamAI 原生内置** | `teamai benchmark run --sandbox` 与 `teamai-score`（`team: [none, pulled]`、`without`、`role`、`calibration`）[^teamai-benchmarks][^teamai-scorers] | **同样的任务**，带上团队 Harness / Recall 比"裸用 AI"通过率高多少、快多少、每通过一个任务成本是多少？ |
| **L3 组织交付结果层** | **外部产研平台补充（非 `teamai-cli` 内置）** | 组织现有的 Git 托管平台、需求/工单系统、缺陷库、CI 平台（需自行按复杂度分桶导出） | PRD 评审一次通过率、PR Review 返工轮次、Coding-to-Merge 周期、线上缺陷逃逸率是否改善？ |

### 2. 基建已就绪后的三轨基线建立方法（Baseline Playbook）

当团队已完成 `teamai` 基建部署但尚未留存"引入前数据"时，可并行启动以下三条轨道在 1–2 周内补全可信基线：

1. **轨道 1：离线受控双臂基线（`teamai benchmark` —— 因果证据最硬）**
   - **批量构造真实任务**：利用 `teamai workflow start teamai-sessions-to-tasks --inputs '{"suite":"benchmarks/<role>/baseline","count":12}'` 从最近 30 天（带干净 `start` 与 `solution` 提交）的本地及队友推送会话中筛选任务，工作流自动按 diff 规模分桶（`S=40,3 M=200,10 L=800,30`，更大为 `XL`）；或由产/研/测各选 10 个近期典型工作写成任务并用 `teamai benchmark try` 校验基线有效（`startingCommit` 失败、`solutionCommit` 通过）。[^teamai-benchmarks]
   - **配置无团队资源对照臂（`team: none`）**：在套件中设置 `matrix: { tool: [claude, codex], team: [none, pulled] }`（以及可选的 `team: { without: [<path>] }` + `covers:` 单资源消融），直接量化"零团队资产裸 AI"与"全套团队 Harness"在 **Pass rate（95% Wilson/Newcombe 区间）**、**Median duration** 与 **Cost per passed trial** 上的硬性差值。[^teamai-benchmarks]
2. **轨道 2：历史自然交付基线（T-4~8 周，外部系统即刻回溯）**
   - 从 Git / 需求 / 缺陷系统导出过去 2–4 个完整迭代的交付数据。**必须按需求/PR 规模分桶后统计中位数（Median）与 P75**，避免单次大需求拉偏均值。
3. **轨道 3：线上静默期与 Pilot 对照基线（T0 ~ T+2 周，双重差分）**
   - 利用 `Team Context` 默认关闭 `recall` 的特性[^teamai-knowledge]，前 1–2 周可先只开启用量上报与抽样评分记录摩擦基线；同时借助 `manifest/roles.yaml` + `manifest/members.yaml` 或 `teamai pull --team-ref <branch>`[^teamai-distribution]，先选 1–2 个小组做 Pilot 试点，与同质未启用组并行对比，剥离季度/业务节奏波动。

### 3. 产品 / 研发 / 测试 三大角色通用原型指标矩阵

通过 `manifest/roles.yaml` 将组织划分为 `pm`、`dev`、`qa` 三个正交角色命名空间（并为每个角色独立挂载 `skills`、`scorers`、`benchmarks`），即可实现分层隔离度量：

| 角色 | 核心提效场景 | L1：TeamAI 原生过程指标 | L2：受控 Benchmark & 目录化 Scorer | L3：外部组织交付指标（非 CLI 内置） |
| :--- | :--- | :--- | :--- | :--- |
| **产品（PM）** | PRD 撰写与边界查漏、历史业务规则检索、AC 验收条件生成 | • PM 技能用量与健康分（`usage 60 + freshness 40`）[^design-team-intelligence]<br>• `teamai-routing` 精确率与召回率[^teamai-scorers]<br>• `teamai-adoption` 文档采纳与双重采纳率[^teamai-knowledge][^teamai-scorers]<br>• `correction` 纠偏率（可在 `sharing.intervention.correctionKeywords` 补充产品术语）[^teamai-dashboard] | • 评分器目录 `scorers/pm/prd-completeness/SCORER.md`（`${TEAMAI_SCORER_DIR}` 挂接团队 PRD 规范与正反例）[^teamai-scorers]<br>• Benchmark 套件 `benchmarks/pm/baseline/`（`successCriteria` 评估异常流/埋点/权限覆盖）[^teamai-benchmarks] | • PRD 评审一次通过率（↑）<br>• 研/测对 PRD 返工澄清次数（↓）<br>• 同复杂度 PRD 编写周期中位数（↓）<br>• 因边界遗漏引发的变更单比例（↓） |
| **研发（Dev）** | 读懂老代码（`teamwiki`）、规范编码、Code Review、排障与踩坑沉淀 | • 按角色隔离的技能覆盖率与 `teamai-routing`[^teamai-scorers]<br>• `Session Outcomes` 中产出 `pr` 与 `learning` 的会话占比及每会话干预数[^teamai-reporting]<br>• 摩擦信号（`interrupt`/`toolReject`/`correction`）占比[^teamai-dashboard]<br>• `learnings` 晋升率（置信度 `>=0.90`）[^teamai-knowledge] | • 评分器 `scorers/dev/review-quality.md` + `self-improvement` 周度回归[^teamai-self-improvement]<br>• Benchmark `benchmarks/dev/baseline/`（带 `startingCommit` 与 `check.add` 隐藏测试）对比 `team: [none, pulled]` 与 `without` 消融[^teamai-benchmarks] | • PR 首次 Review 返工轮次与规范类 Comment 密度（↓）<br>• Coding-to-Merge 周期中位数（↓）<br>• CI 首次单测通过率（↑）<br>• 同类已知踩坑复发率（↓）<br>• 新人独立合入首个 PR 周期（↓） |
| **测试（QA）** | 基于 PRD + 代码变更设计用例、边界异常补全、自动化脚本编写 | • QA 技能与 `teamai-recall` 结合 `teamwiki` 代码图谱的双重采纳率[^teamai-knowledge]<br>• `attended` vs `unattended`（CI）会话成功率与缓存读取节省占比[^teamai-reporting][^teamai-dashboard]<br>• 测试排坑 `learnings` 留存与健康度[^teamai-dashboard] | • 评分器目录 `scorers/qa/testcase-coverage/SCORER.md`（正反例/幂等/并发覆盖标准）[^teamai-scorers]<br>• Benchmark `benchmarks/qa/baseline/`（给定变更 diff 生成用例或通过测试脚本的通过率与每通过任务成本）[^teamai-benchmarks] | • 需求评审到用例就绪周期（↓）<br>• 线上缺陷逃逸率（Escaped Defects，↓）<br>• 自动化脚本产出效率与一次跑通率（↑）<br>• 提测打回率（↓） |

#### 最小纯净室配置参考原型

```yaml
# manifest/roles.yaml — 按产/研/测隔离技能、评分器与基准套件
roles:
  - id: pm
    resources: { knowledge: [pm], skills: [pm], scorers: [pm], benchmarks: [pm] }
  - id: dev
    resources: { knowledge: [dev], skills: [dev], scorers: [dev], benchmarks: [dev] }
  - id: qa
    resources: { knowledge: [qa], skills: [qa], scorers: [qa], benchmarks: [qa] }
```

```yaml
# benchmarks/dev/baseline/SUITE.yaml — 离线"裸 AI vs. 团队资产"双臂基准
schemaVersion: v1alpha1
name: dev-baseline
description: Measure pass rate, duration, and cost per passed trial with vs. without team harness.
repo: https://github.com/acme/app.git
defaults:
  tool: claude
  model: strong
matrix:
  tool: [claude, codex]
  team: [none, pulled]
repetitions: 3
calibration: { rate: 20 }   # 对 check 失败的 trial 抽样 20% 校准评判假阳性率
timeout: 45m
```

```markdown
<!-- scorers/pm/prd-completeness/SCORER.md -->
---
labels:
  - { value: good, score: 1, description: "Covers happy path, error states, permissions, and metrics." }
  - { value: partial, score: 0.5, description: "Main flow is clear but misses boundary or observability criteria." }
  - { value: bad, score: 0, description: "Misses core acceptance criteria or introduces contradictory rules." }
passingScore: 1
samplingRate: 25
sessions: true
model: fast
---
Judge the PRD artifact against ${TEAMAI_SCORER_DIR}/rubric.md and ${TEAMAI_SCORER_DIR}/examples/good.md.
```

### 4. 落地量化必须守住的 6 项实证工程防线

1. **避免 `team: none` 被本机 User Scope 污染**：`teamai benchmark` 在检测到本机 User Scope 会向 `team: none` 的工具交付资源时会直接拒绝启动[^teamai-benchmarks]；所有基准与回归对比必须在干净无状态 CI Runner（`--sandbox`）运行。
2. **对齐多工具观测水位与 `verified` 隔离约束**：如 [TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md) 与 [评分器指南](../sources/teamai-measurement-guides-summary.md) 实证，**Cursor** 不支持 Benchmark 且 CLI 侧 Recall 为 `✗v`，**Antigravity** 不报模型名导致费用显示 `unpriced`，且 `best-effort` 工具（CodeBuddy、WorkBuddy、Cursor CLI、Pi、Antigravity CLI）不能评判声明 `isolation: verified` 的评分器[^teamai-scorers]。切忌将"工具未上报"误读为"某角色效率低"。
3. **冻结度量期 Rubric，并通过终端人工标注校准 Judge**：修改评分器或评分器目录中任意文件都会生成新哈希并拆分统计口径[^teamai-scorers]，因此每个基线/对比周期内必须冻结 Rubric；同时由成员在**自己终端**执行 `teamai score --session <id> --scorer <name> --label <val> --push`（Agent 内执行会被 `invoke: deny` 拦截）标注样本，配合 Benchmark `calibration: { rate }` 盯紧 Judge-Human 一致率与假通过率[^teamai-scorers][^teamai-benchmarks]。
4. **配齐 `manifest/members.yaml`，且知晓 `role` 与 `team: none` 互斥**：仅配置 `manifest/roles.yaml` 而不配置 `manifest/members.yaml` 时，未设角色的成员会接收全量技能导致三大角色数据串味[^teamai-distribution]；此外 Benchmark 中带 `role:` 的 arm 需要团队资源供选择，不能同时设 `team: none`[^teamai-benchmarks]。
5. **正确理解 `tracked_changes`、`not separated` 与未上报成员口径**：会话起止工作区有未提交修改会被 `digest` 与 `sessions-to-tasks` 拒收[^teamai-self-improvement][^teamai-benchmarks]；95% 区间跨过零时显示 `not separated` 表示样本量尚不足以区分偶然波动，应增加任务数或 `repetitions` 而非强下结论[^teamai-benchmarks]；Dashboard 团队 Token 汇总会将未上报或关闭上报的成员排除并列出，**不会按 0 拉低均值**[^teamai-dashboard]。
6. **严禁做个人调用排行榜**：历史设计稿明确将 Contributor Leaderboard 列为 `NOT in Scope`[^design-team-intelligence]；所有度量只能聚合到 **角色（`pm`/`dev`/`qa`）、项目、工作流与资产健康度** 维度，防止 KPI 异化出刷技能次数与注水 learnings。

### 5. 建议的 4 周实施节奏（从冻结基线到首轮 ROI 复盘）

| 阶段 | 核心动作 | 产出物 / 验证门禁 |
| :--- | :--- | :--- |
| **Week 0（口径冻结）** | 配置 `manifest/roles.yaml` + `members.yaml`；从外部系统拉取 T-4~8 周复杂度分桶交付基线；构造 `benchmarks/<role>/baseline/SUITE.yaml` 并用 `teamai benchmark try` 验通 | L3 历史基线表 + 角色隔离生效（`teamai doctor` 无告警） |
| **Week 1（离线双臂 + 轻量遥测）** | CI 跑通 `team: [none, pulled]` 双臂基线；开启 `usage` 上报与 `scorers/scoring.yaml`（设置 `daily_limit` 控成本）；各角色人工终端标注 15–20 条会话 | L2 "裸 AI vs. 团队 Harness" 增益基线 + Judge-Human 一致率校验 |
| **Week 2–3（Pilot 运行与盘活）** | 试点团队日常运行 + 按需启用 `recall`；每周查看 `teamai digest` 与 `teamai dashboard` 改进中心，执行 `recall maintenance --update-quality` 清理高召回低采纳资产 | L1 技能精确率/召回率、双重采纳率与纠偏率连续周趋势 |
| **Week 4（首轮 ROI 汇报）** | 汇总三层证据交付结构化账单：**提升了什么**（L2 任务通过率 + L3 返工/逃逸改善）+ **提升了多少**（95% 置信区间 Delta）+ **净投入产出**（`Cost per passed trial` 与 Token 费用 vs. 节省的产研测人天） | 面向组织的跨角色 ROI 复盘报告 + 下一周期 `self-improvement` 重点清单 |

### 6. 敏捷故事点与多周迭代（Sprint）校准模式（外部 L3 扩展，非 CLI 内置）

在采用多周敏捷迭代（如 2–3 周 Sprint）的组织中，**故事点可以作为 L3 层的辅助产能指标，但绝不能单独拿“单次迭代多承接了多少故事点”来直接衡量 TeamAI 提效**。

- **单独看故事点的 4 个典型失真**：
  1. **标尺变形（通胀与反向塌缩）**：若估点随体感漂移，常见"因为有 AI 辅助，把原本 5 点的需求改估为 2 点"，导致真实交付变快但迭代总点数反而持平甚至下降。
  2. **缺乏质量约束（快写慢还债）**：前端编码提速若伴随 Review 返工、提测打回或线上逃逸缺陷上升，净吞吐实际下降。
  3. **粗粒度归因噪音**：2–3 周仅产生 1 个数据点，需求复杂度差异、请假插单或底座模型升级都会掩盖真实因果。
  4. **产/测价值被遮蔽**：PM 减少需求澄清返工、QA 提升缺陷拦截与自动化覆盖，通常体现为返工与故障下降而非研发点数上升。
- **可落地的两步校准法**：
  1. **冻结 T0 锚点标尺**：从引入前的最近 3–4 个迭代选出 3 个公认的"历史锚点 Story"（如标准 2 / 5 / 8 点），后续估点**强制对照引入前的传统复杂度标尺**，禁止因 AI 辅助下调单卡点数。
  2. **绑定"锚定产能 × 质量护栏 × TeamAI 因果锚"铁三角**：

| 维度 | 敏捷迭代对照指标 | 用途与判定规则 |
| :--- | :--- | :--- |
| **L3 锚定产能** | 锚定标尺下每迭代有效交付点数（仅计上线且完成 DoD）、同类 5 点 Story 的 Cycle Time、计划达成率 | 基线取过去 3–4 个迭代中位数；验证是否真的能多接且按期交付 |
| **L3 质量护栏** | 每交付故事点的线上逃逸缺陷数（Defects / SP）、提测打回率、PR Review 返工轮次、PRD 一次通过率 | 缺一不可的反向约束：仅当质量护栏**不恶化或改善**时，产能增长才算真实提效 |
| **L2/L1 TeamAI 因果锚** | 迭代末运行 `teamai benchmark`（`team: [none, pulled]`）[^teamai-benchmarks]；30 天 `teamai digest` 纠偏率与 Recall 采纳率[^teamai-reporting] | 将"多出来的产能"归因到团队 Harness 与上下文沉淀，剥离底座模型变化 |

- **三迭代稳健推进节奏**：基线回溯期先锁定锚点 Story 与中位数基线 → **第 1 个迭代**暂不强加点数，重点观察是否"提前 2–3 天高质量封版且提测打回下降" → **第 2–3 个迭代**再利用省出的缓冲稳健扩容 10%–15% 同标尺故事点。

## 开放论题验证

1. **对 [purpose.md](../../purpose.md) Thesis 1 的增量验证**：本次增量纳管并编译了 `benchmarks.md`、`dashboard.md`、`reporting.md`、`scorers.md` 四份一手高密度指南（共约 240 KB 原文），将其中的统计区间语义、成本核算规则、隔离级别与会话成果口诀收拢为跨角色可执行方案，进一步验证了大型 CLI 文档编译后的检索与决策压缩效用。
2. **对 [purpose.md](../../purpose.md) Thesis 3 的增量验证**：本文全程采用 `acme` 通用占位符与零私有信息表述，同时在结构上明确切分 `teamai-cli` 原生能力与外部组织交付指标，可直接通过 `vault-query --federated --patterns-path ./teamai-vault` 被下游任意研发团队的私有知识卷零泄露复用。

## 关联知识节点

- 源摘要：[Benchmark、Dashboard、用量上报与评分器指南摘要](../sources/teamai-measurement-guides-summary.md) · [默认工作流与默认评分器契约摘要](../sources/teamai-workflows-and-scorers-defaults.md) · [Git 原生记忆与团队智能平台历史设计稿摘要](../sources/teamai-memory-and-intelligence-designs.md)
- 核心概念：[Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md)
- 实体与模式：[TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md) · [执行态 TeamWiki 与规范态 OKF 知识卷的事实边界](../patterns/teamai-vs-okf-vault-boundaries.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](teamai-architecture-synthesis.md) · [TeamAI 权限治理与安全边界](teamai-permissions-and-security-boundaries.md)

[^teamai-benchmarks]: TeamAI Benchmarks Guide (`raw/teamai-guide-benchmarks.md`).
[^teamai-dashboard]: TeamAI Dashboard Guide (`raw/teamai-guide-dashboard.md`).
[^teamai-reporting]: TeamAI Reporting Guide (`raw/teamai-guide-reporting.md`).
[^teamai-scorers]: TeamAI Scorers Guide (`raw/teamai-guide-scorers.md`).
[^teamai-distribution]: TeamAI Distribution Guide (`raw/teamai-guide-distribution.md`).
[^teamai-self-improvement]: TeamAI Self-Improvement Guide (`raw/teamai-guide-self-improvement.md`).
[^teamai-knowledge]: TeamAI Team Context Guide (`raw/teamai-guide-knowledge.md`).
[^design-team-intelligence]: Team Intelligence Platform Design (`raw/teamai-design-team-intelligence-platform.md`).
