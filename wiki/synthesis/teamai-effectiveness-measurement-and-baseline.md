---
title: "TeamAI 组织提效量化与多角色基线建立指南"
type: synthesis
description: "基于 teamai-cli v0.22.0 原生遥测、Scorer 与 Benchmark 双臂能力，构建面向产/研/测三角色的组织提效量化体系、基线建立模式与研/测首轮试点 Top 3 最小化指标包。"
created: "2026-12-16"
updated: "2026-12-17"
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
  - id: teamai-runtime-sandbox
    resource: "/raw/teamai-guide-runtime-sandbox.md"
    title: "TeamAI Sandbox Runtime Guide (zh-CN)"
  - id: teamai-workflow-advanced
    resource: "/raw/teamai-guide-workflow-advanced.md"
    title: "TeamAI Advanced Workflow Guide (zh-CN)"
  - id: teamai-sharing
    resource: "/raw/teamai-guide-sharing.md"
    title: "TeamAI Sharing Guide (zh-CN)"
  - id: teamai-reference
    resource: "/raw/teamai-guide-reference.md"
    title: "TeamAI Reference Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:12:00Z" }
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
- **首轮试点最小化包（研/测 Top 3）**：首期可暂缓产品角色与重型平台建设，仅寄生于「现有 Git/工单/缺陷平台 + TeamAI Benchmark」两套数据源，围绕 **效率 / 质量 / 组织能力** 对称三维模型落地 6 个核心指标，并将 Skill 调用次数、Recall 采纳率、AI 代码占比、故事点增长率等 8 项明确降级为过程诊断指标。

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
   - **配置无团队资源对照臂（`team: none`）**：在套件中设置 `matrix: { tool: [claude, codex], team: [none, pulled] }`（以及可选的 `team: { without: [<path>] }` + `covers:` 单资源消融），直接量化"零团队资产裸 AI"与"全套团队 Harness"在 **Pass rate（单 arm/评分器为 95% Wilson 区间；Dashboard 对比页签为配对 95% Newcombe 区间）**、**Median duration** 与 **Cost per passed trial（CLI 标记 `dominates`/`dominated`，Dashboard 标 `占优`/`互不占优`/Pareto）** 上的硬性差值。[^teamai-benchmarks][^teamai-dashboard]
2. **轨道 2：历史自然交付基线（T-4~8 周，外部系统即刻回溯）**
   - 从 Git / 需求 / 缺陷系统导出过去 2–4 个完整迭代的交付数据。**必须按需求/PR 规模分桶后统计中位数（Median）与 P75**，避免单次大需求拉偏均值。
3. **轨道 3：线上静默期与 Pilot 对照基线（T0 ~ T+2 周，双重差分）**
   - 利用 `Team Context` 默认关闭 `recall` 的特性[^teamai-knowledge]，前 1–2 周可先只开启用量上报与抽样评分记录摩擦基线；同时借助 `manifest/roles.yaml` + `manifest/members.yaml` 或 `teamai pull --team-ref <branch>`[^teamai-distribution]，先选 1–2 个小组做 Pilot 试点，与同质未启用组并行对比，剥离季度/业务节奏波动。

### 3. 产品 / 研发 / 测试 三大角色通用原型指标矩阵

通过 `manifest/roles.yaml` 将组织划分为 `pm`、`dev`、`qa` 三个正交角色命名空间（并为每个角色独立挂载 `skills`、`scorers`、`benchmarks`），即可实现分层隔离度量：

> 若组织处于首轮试点阶段、希望以零自建平台成本快速落地，可直接先采用下文 **§7 研发 / 测试 Top 3 最小化指标包**，将本表中 L1 过程指标降级为排障诊断信号。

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
3. **冻结度量期 Rubric，并通过终端人工标注校准 Judge（兼顾批量抽样成本陷阱）**：修改评分器或评分器目录中任意文件都会生成新哈希并拆分统计口径[^teamai-scorers]，因此每个基线/对比周期内必须冻结 Rubric；同时由成员在**自己终端**执行 `teamai score --session <id> --scorer <name> --label <val> --push`（Agent 内执行会被 `invoke: deny` 拦截）标注样本，配合 Benchmark `calibration: { rate }` 盯紧 Judge-Human 一致率与假通过率[^teamai-scorers][^teamai-benchmarks]。注意在 `batch: true` 下配置低 `samplingRate` 会因逐评分器独立抽样导致多评分器仍高频触发调用（10 个评分器配 `samplingRate: 25` 仍有约 94% 会话触发），降低批量评分开销应调低 **`daily_limit`** 而非 `samplingRate`[^teamai-scorers]。
4. **配齐 `manifest/members.yaml`，且知晓 `role` 与 `team: none` 互斥**：仅配置 `manifest/roles.yaml` 而不配置 `manifest/members.yaml` 时，未设角色的成员会接收全量技能导致三大角色数据串味[^teamai-distribution]；此外 Benchmark 中带 `role:` 的 arm 需要团队资源供选择，不能同时设 `team: none`[^teamai-benchmarks]。
5. **正确理解 `tracked_changes`、`leftOut`、`not separated` 与未上报成员口径**：`self-improvement` 会因 `tracked_changes` 拒收有未提交修改的失败会话[^teamai-self-improvement]，而 `sessions-to-tasks` 的 `session list` 则返回 8 种精确 `leftOut` 字面量（如 `started with tracked files modified`、`ended on the commit it started at` 等，从会话贡献过 learning 不会被排除）[^teamai-benchmarks]；95% 区间跨过零时显示 `not separated` 表示样本量尚不足以区分偶然波动，应增加任务数或 `repetitions` 而非强下结论[^teamai-benchmarks]；Dashboard 团队 Token 汇总会将未上报或关闭上报的成员排除并列出，**不会按 0 拉低均值**（且其窗口视图仅计 Prompt tokens，全时总计才含 output）[^teamai-dashboard]。
6. **严禁做个人调用排行榜**：历史设计稿明确将 Contributor Leaderboard 列为 `NOT in Scope`[^design-team-intelligence]；所有度量只能聚合到 **角色（`pm`/`dev`/`qa`）、项目、工作流与资产健康度** 维度，防止 KPI 异化出刷技能次数与注水 learnings。

### 5. 建议的 4 周实施节奏（从冻结基线到首轮 ROI 复盘）

| 阶段 | 核心动作 | 产出物 / 验证门禁 |
| :--- | :--- | :--- |
| **Week 0（口径冻结）** | 配置 `manifest/roles.yaml` + `members.yaml`；从外部系统拉取 T-4~8 周复杂度分桶交付基线；构造 `benchmarks/<role>/baseline/SUITE.yaml` 并用 `teamai benchmark try` 验通 | L3 历史基线表 + 角色隔离生效（`teamai doctor` 无告警） |
| **Week 1（离线双臂 + 轻量遥测）** | CI 跑通 `team: [none, pulled]` 双臂基线；开启 `usage` 上报与 `scorers/scoring.yaml`（设置 `daily_limit` 控成本）；各角色人工终端标注 15–20 条会话 | L2 "裸 AI vs. 团队 Harness" 增益基线 + Judge-Human 一致率校验 |
| **Week 2–3（Pilot 运行与盘活）** | 试点团队日常运行 + 按需启用 `recall`；每周查看 `teamai digest` 与 `teamai dashboard` 改进中心，执行 `recall maintenance --update-quality` 清理高召回低采纳资产 | L1 技能精确率/召回率、双重采纳率与纠偏率连续周趋势 |
| **Week 4（首轮 ROI 汇报）** | 汇总三层证据交付结构化账单：**提升了什么**（L2 任务通过率 + L3 返工/逃逸改善）+ **提升了多少**（95% 置信区间 Delta）+ **净投入产出**（`Cost per passed trial` 与 Token 费用 vs. 节省的产研测人天） | 面向组织的跨角色 ROI 复盘报告 + 下一周期 `self-improvement` 重点清单 |

### 6. 敏捷故事点与多周迭代（Sprint）校准模式（外部 L3 扩展，非 CLI 内置）

在采用多周敏捷迭代（如 2–3 周 Sprint）的组织中，**故事点可以作为 L3 层的辅助产能指标，但绝不能单独拿“单次迭代多承接了多少故事点”来直接衡量 TeamAI 提效**。在首轮最小化试点中（见 §7），**故事点增长率不建议作为核心提效指标**；仅当组织管理层明确要求 Sprint 级产能对账时，才按本节锚点法作为辅助校准。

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

### 7. 首轮试点最小化指标包：研发 / 测试 Top 3 对称三维模型（MVP Pilot）

如果组织在首轮试点阶段暂时忽略产品角色（PM），并希望在**零自建重型度量平台**的前提下直接跑通可信赖的提效验证，建议研发与测试各自只锁定 **3 个核心指标**。

#### 7.1 筛选标准与对称三维模型（与三层漏斗映射）

5 条准入筛选标准：**业务价值高、采集成本低、统计口径稳定、能够形成改进闭环、不容易诱发 KPI 异化**。据此构建研发与测试对称的三维评价模型，并精准锚定在前述三层归因漏斗的 **L3（外部交付）** 与 **L2（TeamAI Benchmark）**：

| 价值维度 | 对应归因层 | 研发角色核心指标 | 测试角色核心指标 |
| :--- | :--- | :--- | :--- |
| **效率** | **L3 外部交付** | 同复杂度需求交付周期（Cycle Time）↓ | 同复杂度测试任务交付周期 ↓ |
| **质量** | **L3 外部交付** | PR Review 首轮通过率 ↑ | 线上缺陷逃逸率（Escaped Defect Rate）↓ |
| **组织能力** | **L2 TeamAI Benchmark** | 团队 Harness 受控任务通过率增益 ↑ | 受控测试任务缺陷检出率增益 ↑ |

- **战略定位分水岭**：前两项（效率 + 质量）回答"**组织今天的真实生产能力是否提升**"；第三项（组织能力）回答"**团队沉淀下来的 Skills、知识与工程规范能否真正转化为可复用、可迁移、可持续演进的边际生产力**"——这正是 **AI 原生组织**与普通 AI 辅助研发组织之间最值得验证的本质差异。
- **归因边界声明**：第三项受控基准增益**不能直接解释**前两项真实交付指标的全部变化（后者还受需求波动、Review 流程与跨团队协作等系统因素影响），二者应作为"受控因果锚 × 真实交付结果"交叉印证，而非线性划等号。

#### 7.2 研发 / 测试 Top 3 指标规格卡

| 编号与角色 | 核心指标 | 统计口径与控制要求 | 数据源 | 价值与落地难度 |
| :--- | :--- | :--- | :--- | :--- |
| **研发 01** | **同复杂度需求交付周期（Cycle Time）** | 口径：需求进入开发状态至代码合入时间；按复杂度分桶统计 **Median、P75**（衡量是否真正加快交付而非仅加快编码） | 需求管理平台 + Git | 业务价值：极高 · 落地难度：低至中 |
| **研发 02** | **PR Review 首轮通过率** | 口径：首次正式 Review 无需实质性修改的 PR 数 / 参评 PR 总数；**排除纯格式修改、机器人评论**等噪音（防止把编码成本转嫁给 Reviewer） | Git 平台 | 业务价值：高 · 落地难度：低 |
| **研发 03** | **团队 Harness 受控任务增益** | 口径：`team: [none, pulled]` 双臂任务通过率差值[^teamai-benchmarks]；固定模型、任务、验收标准与运行预算；辅观每成功任务成本与耗时 | TeamAI Benchmark | 业务价值：高 · 落地难度：中 |
| **测试 01** | **线上缺陷逃逸率（Escaped Defect Rate）** | 口径：上线后发现的缺陷 / 同批次上线前后发现的缺陷总数；固定上线后观察窗口并按严重程度分层 | 缺陷管理平台 | 业务价值：极高 · 落地难度：低至中（**存在观测滞后**） |
| **测试 02** | **同复杂度测试任务交付周期** | 口径：测试输入就绪至测试任务验收完成时间（覆盖分析、用例设计、脚本编写及执行验证完整过程）；按任务类型与复杂度分桶，避免混合统计 | 测试管理平台 / 工单系统 | 业务价值：高 · 落地难度：低至中 |
| **测试 03** | **受控测试任务缺陷检出率增益** | 构造包含已知缺陷或人工注入缺陷的基准任务集，用 TeamAI Benchmark 做裸 AI 与团队测试资产双臂对照[^teamai-benchmarks]；统计检出率增益并约束误报率（可配合 `calibration`）与执行成本 | TeamAI Benchmark | 业务价值：极高 · 落地难度：中 |

#### 7.3 首期明确不纳入核心 KPI 的 8 项指标（降级为诊断指标）

以下指标均可在 `teamai digest`、`teamai dashboard` 或外部系统作为 L1/过程**诊断信号**定位瓶颈，但不建议作为首期核心提效考核指标：

| 不优先纳入指标 | 不纳入核心提效评价的原因 | 在本体系中的定位 |
| :--- | :--- | :--- |
| **AI 代码生成占比** | 代码量不等于业务价值 | 仅作过程参考，不设目标值 |
| **Skill 调用次数** | 极易刷量（呼应 §4 禁做个人排行榜） | 归入 L1 资产覆盖诊断（`usage`） |
| **Token 消耗量** | 投入不等于产出 | 仅作 `Cost per passed trial` 成本分母观察 |
| **Recall 采纳率** | 采纳不代表知识正确有效（置信度仅为活跃度分[^teamai-knowledge]） | 归入 L1 知识维护信号（`recall maintenance`） |
| **测试用例生成数量** | 容易产生大量低价值冗余用例 | 不可替代缺陷检出率与逃逸率 |
| **自动化测试脚本数量** | 忽略缺陷检出能力与长期维护成本 | 不可替代检出率增益与周期改善 |
| **Sprint 故事点增长率** | 标尺漂移、归因困难 | 默认不纳入；仅在明确要求时按 §6 锚点法校准使用 |
| **人工干预次数** | 必要的人类纠偏本身具有工程价值，不应简单追求归零 | 归入 L1 摩擦信号（触发 `learnings` 沉淀） |

#### 7.4 最小化双数据源落地方案与前置核验

首期只需保留**两套数据源**，无需自建任何度量后台：

| 度量系统 | 职责 | 落地节奏 |
| :--- | :--- | :--- |
| **现有 Git、工单及缺陷管理平台** | 研发与测试的效率、质量核心指标（L3） | **每个 Sprint** 复盘一次真实交付指标（按复杂度分桶看 Median/P75 与质量护栏） |
| **TeamAI Benchmark** | 团队知识与 Harness 的受控增益验证（L2） | 研/测各先构建 **10–15 个代表性基准任务**作探索性实验，**每月**运行一次固定基准集（若出现 `not separated` 按 §4 补足样本或 `repetitions`[^teamai-benchmarks]） |

> **诚实前置核验边界**：上述 Top 3 排序与口径基于通用业务价值和实施成本推导，正式纳入组织试点前，必须结合实际团队的工单流转字段、PR Review 流程噪音以及缺陷库归因完整性完成实测核验。

### 8. 首轮试点工程护栏与契约落地补遗（4 篇精编译 × §7 交叉碰撞）

> **本节说明**：本节内容来自对四篇逐篇精编译源摘要（[Benchmarks 指南精编译](../sources/teamai-guide-benchmarks-digest.md)、[Scorers 指南精编译](../sources/teamai-guide-scorers-digest.md)、[Dashboard 指南精编译](../sources/teamai-guide-dashboard-digest.md)、[Reporting 指南精编译](../sources/teamai-guide-reporting-digest.md)）与 **§7 首轮试点最小化指标包：研发 / 测试 Top 3 对称三维模型（MVP Pilot）** 的交叉碰撞，旨在将 §7 的业务指标包对齐到 `teamai-cli` 底层工程契约，提前封堵首轮试点中最易导致数据失效或口径失真的隐藏雷区。

#### 8.1 测试 03 / 研发 03 的原生落地契约与研发 02 减噪杠杆

- **测试 03（受控缺陷检出率增益）的原生基准构造**：
  - 直接采用任务 YAML 的 **`check.add` 对象形态（`{ from, to }`）+ `check.protect`** 即可构造已知/人工注入缺陷基准集：**无需 `solutionCommit`**，将检验脚本存放在套件目录，直到 check 阶段才按字节写入（保留可执行位），并由 `check.protect` 在校验前还原受保护路径防止 Agent 篡改测试代码。[^teamai-benchmarks]
  - **2 条必守工程红线**：① `setup` 在写入 `check.add` **之后**执行，`setup` 命令严禁包含 `git clean -fdx`（否则会直接删掉刚注入的检验脚本）；② `check.protect` 严禁包含 `setup` 构建目录、Git LFS / `eol=crlf` 文件或子模块（字节不一致会直接报错中止）。[^teamai-benchmarks]
- **误报率约束与成本性价比边界**：
  - 通过混合任务（`check` + `successCriteria`）搭配 `calibration: { rate: 10~20 }` 与覆写第 3 个内置默认评分器 **`scorers/teamai-correctness.md`**（自定义命中真缺陷 / 误报 / 漏报等多级标签，超过 2 个标签时 Arm 表自动多出 `Mean correctness score` 列）来约束误报率；一旦假阳性 95% 区间严格 `> 0`，Dashboard 会自动将校准面板置顶告警。[^teamai-benchmarks][^teamai-dashboard]
  - `Cost per passed trial` 的 `dominates`/`dominated` **仅看点估计、不证明相当**（首期 10–15 题小样本下 0 pp 差值的 95% 区间可能宽达 ±30 pp），且任一 pass 缺少成本即令整条 trial 标为 `incomplete`、不打 `dominates` 标记。[^teamai-benchmarks]
- **研发 02（PR Review 首轮通过率）的上游减噪杠杆**：
  - 可在交付 PR 的工作流步骤上开启 **`deliver: pr` 三阶段预判（`check` → `ci` → `protected`）**，以零 LLM token 成本提前拦截单测、CI 与受保护路径失败，从源头减少进入人工 Review 的低级返工。[^teamai-scorers]

#### 8.2 月度固定基准集防失效的 4 道工程护栏（针对 §7.2 / §7.4）

1. **严禁本机跑正式基准（防泄题）**：本机运行 Benchmark 时主目录保持原样（不剥离登录态与 MCP），且本机团队检出及 trial 旁安装副本包含 `benchmarks/` 与 check 文件——能搜索本机的 Agent **可能直接找到答案导致泄题**。月度固定基准必须跑在隔离 CI Runner（`--sandbox` + `strict: true`，精确扣留 8 个凭据变量）。[^teamai-benchmarks]
2. **核查 `unenforced` 预算与本地工具支持面**：`trial.budget.tokens` 在 **Codex（结束才报）和 CodeBuddy（运行时不计数）上均为 `unenforced: ['budget']`**，`trial.max_turns` 仅传给 Claude，且本地驱动在 trial 上当前支持 `claude`、`codex`、`opencode`。月度复盘须核查 Arm 表的 **`Deviations` 与 `Not verified` 列**，避免误以为预算约束已生效。[^teamai-benchmarks]
3. **防跨月断配与自评偏差**：只要修改任务文件或任务级 `scorers`（改变 `sourceHash`），或变动评判器 `rubric` / `tool` / `model` / `effort` / `batched` 任一项，`--fail-on-regression` 与 Dashboard 对比页即会**排除配对甚至退化为 `no_comparable`（0 对可比）**；部分 `--task`/`--arm` 运行不会顶替 Dashboard 的 `当前` 版本；多工具横评应给评分器指定非参评 `tool` 规避自评提醒。[^teamai-benchmarks][^teamai-dashboard]
4. **退出码 `0` 与并行度陷阱**：**`teamai benchmark run` 即使全部 trial 失败、只要 check 正常运行仍退出 `0`**，因此 CI 门禁不能只看退出码 `0`，必须加 `--fail-on-regression` 或解析 `done.json`（`data.done.outputs.table`）；调高 `parallel` 时须同步设置本机 `workflows.max_parallel`，且不同 `parallel` 的运行因限流与资源竞争不可直接横向对比耗时。[^teamai-benchmarks]

#### 8.3 为 §7.3「8 项诊断指标」补齐底层采集实证

| `§7.3` 已降级指标 | 4 篇精编译揭示的底层采集实证（为什么不仅业务易异化，采集口径也不宜作核心 KPI） |
| :--- | :--- |
| **Skill 调用次数** | 改进中心中的次数为**全时累计**而非 7/30/90 天窗口值，且 macOS/Linux 上非原生 turn-ID 工具存在后台 prompt hook 竞态可能**静默漏计首轮调用**[^teamai-dashboard]；调用识别跨 4 类文法且仅计已安装技能[^teamai-reporting] |
| **Recall 采纳率** | `teamai-adoption` 只读取 `recalled/<hash>.md` **前 1,200 字符**，且锁竞争写入的延迟 recall 日志会在 **30 天后过期**——底层采集本身存在截断与过期误差[^teamai-scorers] |
| **Token 消耗量** | Dashboard 团队窗口**仅含 Prompt tokens（不含 output）**、`agy` 不报模型名仅计 token、企业网关未配 `modelAliases` 显式标 unpriced 且历史价格冻结——仅适合作 `Cost per passed trial` 分母观察[^teamai-dashboard] |
| **人工干预次数** | Cursor Stop-hook 会排除配额与模型错误且重复触发幂等，团队自定义 `correctionKeywords` 须等下次 `pull` 后对新输入生效——跨工具原始计数口径天然难以拉齐[^teamai-dashboard] |

#### 8.4 首轮启动前 5 条必查清单与跨面板口径对齐（衔接 §4 / §5 / §7.4）

1. **双边关闭 `unattended` 默认值**：`sessions.unattended` 默认值为 **`auto`**（与 `attended: off` 不对称）。首期若只跑 Benchmark 而暂不开启无人值守自动会话评判与上传，必须在 `teamai.yaml`（`sessions.publish.unattended: off`）和 `scorers/scoring.yaml`（`sessions.unattended: off`）**两边同时关闭**。[^teamai-scorers]
2. **10–15 题低痛构造与无 `init` 验题**：用 `teamai-sessions-to-tasks` 从历史会话构造种子任务时，需提前规避 8 种 `leftOut` 排除条件（如起止含未提交修改、未产生新 commit；注意从会话贡献过 learning 不会被排除）；使用 `teamai benchmark try <task.yaml>` 验题**无需 `teamai init`**。[^teamai-benchmarks]
3. **避开多命名空间 `batch` 死锁、旧 CLI 与临时 Runner 丢数**：同时挂载多角色命名空间（如 `dev` + `qa`）时，若 `scorers/<ns>/scoring.yaml` 配了冲突的 **`batch` 布尔值**，会直接导致成员收不到任何评判任务；启用 `scoring.sessions` 前须升级本机（含 driver 内置）旧版 `teamai` CLI 防抢租约删 rubric；CI 临时容器销毁前必须执行 `teamai score --drain`（非无人值守 shell 须加 `TEAMAI_MODE=unattended`）。[^teamai-scorers]
4. **Rubric 迭代配对保留与空跑验证**：仅修改提示词或标签 `description` **不会破坏已有人工标签配对**（可直接校验新版 Rubric 的 Judge-Human 一致率），修改标签 `value` 或 `passingScore`/分值则必须重标；`teamai-routing` 修改某个 skill 的 `description` 不换 rubric 哈希；新写评分器可用 `teamai score --scorer ./path.md`（`teamai-try-scorer` 自动附带 `control: true` 空跑对照）防止“空跑也判通过”。[^teamai-scorers]
5. **轻量 API 与跨面板口径对齐**：免建平台可用脚本直读 `GET /api/tokens?days=30`、`/api/workspaces`、`/api/tokens/team?days=30&workspace=<id>`，但必须显式对齐三类口径差异——`Token 与费用`（UTC 窗口 + 团队视图不含 output）vs. `本地评分健康`（本地日期 + 排除失败评审）vs. `Session Outcomes`（PR 归因存在 `6h` `idle` 滞后 + 同时产出 PR 与 learning 计入两行不可相加）。[^teamai-dashboard][^teamai-reporting]

#### 8.5 首轮试点最小可拷贝配置包（5 篇 P0 底座 × §7/§8 收口）

本小节将 [Sandbox 运行时指南精编译](../sources/teamai-guide-runtime-sandbox-digest.md)、[Workflow 进阶指南精编译](../sources/teamai-guide-workflow-advanced-digest.md)、[Sharing 指南精编译](../sources/teamai-guide-sharing-digest.md) 与 [Reference 配置参考精编译](../sources/teamai-guide-reference-digest.md) 的工程契约收口为可直接拷贝上线的 MVP Pilot 最小配置包。

##### A. 月度基准真沙箱选型红线表（5 秒避坑）

| 运行后端 / 形态 | 实际 `isolation` 等级 | 月度正式基准准入 | 关键限制与排坑要点[^teamai-runtime-sandbox] |
| :--- | :--- | :--- | :--- |
| **`docker`（Docker Desktop 或 Linux Engine `26.0.0+`/`25.0.5`/`23.0.11`，镜像含 `node`/`git`/`tzdata`）** | **`sandbox`**（带过滤代理） | **推荐准入** | 缺 `node` 或老版本 Docker（CVE-2024-29018）直接降级 `worktree`；Linux Engine 无 `host.docker.internal`，网关地址禁填 `localhost` |
| **`sbx`（Docker Sandboxes microVM）** | **`sandbox`** | **条件准入**（不作评判） | **不支持容器内评判**，必须配 `tools` 兜底跑评判器；严格步骤显式 `env -u GH_TOKEN` 并扣留 `HOME`/`XDG_*`/`SBX_*`/`DOCKER_*` |
| **`vercel`** | **`sandbox`** | **条件准入**（无内网依赖） | 完全无法连宿主机（`localhost` 报 `bad_option`）；`timeout` 限 `1m`–`5h`，单步限时须 `<= 4h55m` |
| **Colima / Lima / Rancher VM 内 Docker、`podman`、`seatbelt`、`bwrap`** | **`worktree`** | **禁止用于正式基准** | 均无法提供严格隔离网络/沙箱，会被 `requires: { isolation: sandbox }` 拒绝或降级 |
| **原生 Windows（带盘符路径）** | 不支持 | **禁止用于沙箱基准** | 当前版本所有沙箱 `init` 均报 `sandbox_unavailable`；须改用 WSL2 或 Linux CI Runner |

##### B. 最小可拷贝团队仓库配置（6 个核心片段）

1. **`teamai.yaml`**（双边关闭无人值守默认自动发布 + 角色/项目交集收窄）：[^teamai-sharing][^teamai-reference]

```yaml
sharing:
  namespaceMerge: intersect
  recall:
    enabled: false
sessions:
  publish:
    attended: ask
    unattended: off
workflows:
  retention: 14d
  driver: local
```

2. **`manifest/roles.yaml` + `manifest/members.yaml`**（仅开 `dev`/`qa` 并在 CI 显式登记 Runner）：[^teamai-distribution]

```yaml
# manifest/roles.yaml
roles:
  - id: dev
    resources: { knowledge: [dev], skills: [dev], scorers: [dev], benchmarks: [dev] }
  - id: qa
    resources: { knowledge: [qa], skills: [qa], scorers: [qa], benchmarks: [qa] }
```

```yaml
# manifest/members.yaml
version: 1
members:
  alice: [dev]
  bob: [qa]
  ci-runner: [dev, qa]   # 必须匹配 CI 的 git config user.name
default: []
```

3. **`scorers/scoring.yaml`**（双边关闭无人值守会话评判 + 统一 `batch` 防命名空间死锁）：[^teamai-scorers][^teamai-reference]

```yaml
sessions:
  attended: off
  unattended: off
daily_limit: 10
skill_routing: false
recall_adoption: false
batch: true
isolation: verified
```

4. **`models/aliases.yaml`**（别名须符合 `[a-z][a-z0-9-]*`，月度内冻结防跨月断配）：[^teamai-sharing]

```yaml
aliases:
  pilot-strong:
    claude: { model: opus, effort: high }
    codex: { model: gpt-6-sol, effort: high }
  pilot-judge:
    claude: sonnet
    codex: gpt-6-sol
```

5. **`sandboxes/pilot-ci.yaml` + `drivers/pilot-ci.yaml`**（`options` 仅允许 `max_parallel` 与 `credentials`）：[^teamai-runtime-sandbox]

```yaml
# sandboxes/pilot-ci.yaml
provider: docker
image: ghcr.io/acme/teamai-pilot-agent:1
warm:
  cache: [package.json, package-lock.json]
  prepare: "npm ci --ignore-scripts"
```

```yaml
# drivers/pilot-ci.yaml
schemaVersion: v1alpha1
name: pilot-ci
tool: claude
runtimes:
  - use: sandbox
    sandbox: pilot-ci
    options:
      max_parallel: 2
      credentials:
        CLAUDE_CODE_OAUTH_TOKEN: env:CLAUDE_CODE_OAUTH_TOKEN
        OPENAI_API_KEY: env:OPENAI_API_KEY
  - use: tools   # 兜底执行仅支持宿主环境变量评判的步骤
```

6. **`benchmarks/qa/baseline/tasks/defect-01.yaml`**（测试 03 无需 `solutionCommit` 的缺陷检出任务原型）：[^teamai-benchmarks]

```yaml
schemaVersion: v1alpha1
title: "Detect seeded idempotency and null-guard regression"
startingCommit: "0123456789abcdef0123456789abcdef01234567"
prompt: |
  Review the recent diff in the checkout and report any defect that breaks idempotency or null safety.
check:
  add:
    - from: checks/verify-seeded-defects.sh
      to: tests/verify-seeded-defects.sh
  protect:
    - tests/verify-seeded-defects.sh
  run: bash tests/verify-seeded-defects.sh
successCriteria: |
  Identify the exact root cause and affected files without false-positive defects.
```
> 注意：`setup` 在写入 `check.add` **之后**运行，严禁含 `git clean -fdx`；`check.protect` 严禁包含 `setup` 构建目录、Git LFS / `eol=crlf` 文件或子模块。[^teamai-benchmarks]

##### C. CI Runner 本机配置与月度标准命令

```yaml
# CI Runner 本机 ~/.teamai/config.yaml（注意：workflows.allow 若填错格式会锁死全部工作流命令）
workflows:
  max_parallel: 2
  sandbox: true
  idle_timeout: 5m
```

```bash
# 月度固定基准标准执行序列（隔离 Linux CI Runner）
teamai pull && teamai doctor
teamai benchmark run dev/baseline --driver pilot-ci --sandbox --fail-on-regression > dev-done.json
teamai benchmark run qa/baseline --driver pilot-ci --sandbox --fail-on-regression > qa-done.json
TEAMAI_MODE=unattended teamai score --drain
```

## 开放论题验证

1. **对 [purpose.md](../../purpose.md) Thesis 1 的增量验证**：本次增量纳管并编译了 `benchmarks.md`、`dashboard.md`、`reporting.md`、`scorers.md` 四份一手高密度指南（共约 240 KB 原文），将其中的统计区间语义、成本核算规则、隔离级别与会话成果口诀收拢为跨角色可执行方案，进一步验证了大型 CLI 文档编译后的检索与决策压缩效用。
2. **对 [purpose.md](../../purpose.md) Thesis 3 的增量验证**：本文全程采用 `acme` 通用占位符与零私有信息表述，同时在结构上明确切分 `teamai-cli` 原生能力与外部组织交付指标，可直接通过 `vault-query --federated --patterns-path ./teamai-vault` 被下游任意研发团队的私有知识卷零泄露复用。

## 关联知识节点

- 源摘要：[Benchmark、Dashboard、用量上报与评分器指南摘要](../sources/teamai-measurement-guides-summary.md) · [Benchmarks 指南精编译](../sources/teamai-guide-benchmarks-digest.md) · [Scorers 指南精编译](../sources/teamai-guide-scorers-digest.md) · [Dashboard 指南精编译](../sources/teamai-guide-dashboard-digest.md) · [Reporting 指南精编译](../sources/teamai-guide-reporting-digest.md) · [Sandbox 运行时指南精编译](../sources/teamai-guide-runtime-sandbox-digest.md) · [Workflow 进阶指南精编译](../sources/teamai-guide-workflow-advanced-digest.md) · [Sharing 指南精编译](../sources/teamai-guide-sharing-digest.md) · [Reference 配置参考精编译](../sources/teamai-guide-reference-digest.md) · [默认工作流与默认评分器契约摘要](../sources/teamai-workflows-and-scorers-defaults.md) · [Git 原生记忆与团队智能平台历史设计稿摘要](../sources/teamai-memory-and-intelligence-designs.md)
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
[^teamai-runtime-sandbox]: TeamAI Sandbox Runtime Guide (`raw/teamai-guide-runtime-sandbox.md`).
[^teamai-workflow-advanced]: TeamAI Advanced Workflow Guide (`raw/teamai-guide-workflow-advanced.md`).
[^teamai-sharing]: TeamAI Sharing Guide (`raw/teamai-guide-sharing.md`).
[^teamai-reference]: TeamAI Reference Guide (`raw/teamai-guide-reference.md`).
