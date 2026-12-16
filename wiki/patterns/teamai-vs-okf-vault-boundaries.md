---
title: "执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界"
type: pattern
description: "作为 TeamWiki 与 Google Knowledge Compiler (OKF v0.3) 知识卷的唯一边界权威，系统界定 Agent-First vs. 人机双消费受众定位、7 维全维度机制对比、核心算法/架构设计迭代的三层单一权威归属与单向协同不变量。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - standard/okf
  - pattern/architecture-boundary
  - depth/l2-operations
  - diataxis/explanation
status: stable
sources:
  - id: teamai-knowledge
    resource: "/raw/teamai-guide-knowledge.md"
    title: "TeamAI Team Context Guide (zh-CN)"
  - id: teamai-overview
    resource: "/raw/teamai-product-overview.md"
    title: "TeamAI Product Overview (zh-CN)"
  - id: design-git-native-memory
    resource: "/raw/teamai-design-git-native-memory.md"
    title: "Git-Native Memory System Design"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T10:05:00Z" }
aliases:
  - "TeamWiki vs OKF Vault"
  - "TeamWiki vs Google KC Wiki"
  - "TeamWiki 受众与边界"
x-kc-complements:
  - "/wiki/concepts/git-native-memory-and-recall.md"
  - "/wiki/synthesis/teamai-architecture-synthesis.md"
  - "/wiki/synthesis/teamwiki-usage-and-cli-reference.md"
---

# 🛠️ 执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界

## TL;DR
- **双脑冲突根因**：当组织同时引入 `teamai-cli`（内置 `learnings/` + `teamwiki/`）与 OKF v0.3 Knowledge Compiler 知识卷时，若不按"事实类别"划定单一权威维护权，同一套架构决策或踩坑记录会在两处分叉漂移。
- **消费受众定位（Agent-First vs. Co-Native）**：TeamWiki 的第一消费者是 **AI Agent**（随编码现场自动注入与召回），人类主要承担边界治理、PR 审阅与顺带代码导览的次级角色；而 Google KC 编译出的 OKF v0.3 Wiki 则是面向 **人机双消费（Human × Agent Co-Native）** 的长程知识图谱。[^teamai-overview][^teamai-knowledge][^design-git-native-memory]
- **正交分工原则**：`teamai-cli` 管**高频执行态资产**（Skills/Rules/Hooks/MCP 分发、会话摩擦捕获的短周期 `learnings/`、源码自动提取的 `teamwiki/evidence/code/` 与 Scorers/Benchmarks）；OKF 知识卷管**低频规范态长程编译资产**（多源异构文档编译、跨概念认识论图谱 `x-kc-*`、单调信任人审盖章与全局 `vault-correct` 事实扫改）。[^teamai-knowledge][^teamai-overview]
- **算法与架构迭代的三层单一权威（实践建议）**：核心算法/架构设计迭代不应以 TeamWiki 作为设计上游，而应按「**源码仓（RFC/代码/回归评测）→ OKF 知识卷（跨版本决策账本与替代链）→ TeamWiki（MR 后自动跟码与高置信防坑规则）**」三层分工。[^teamai-knowledge]
- **单向流转与联邦消费**：高置信 `learnings/`（`>= 0.90`）晋升为团队规则/模式后可反哺 OKF 卷 `wiki/patterns/`；公开净室 OKF 卷（如 `teamai-vault`）可通过 `vault-query --federated --patterns-path` 零基建联邦挂载，避免跨卷手工复制正文。[^teamai-knowledge]

## 适用场景
- 研发组织同时推进 **Agent 执行平台（`teamai-cli`）** 与 **组织知识编译体系（OKF v0.3 / Knowledge Compiler）**，需要制定清晰的单一权威（Single Source of Truth）边界。
- 业务团队需要判断某类内容（代码地图、算法设计 RFC、会议规范、执行踩坑）究竟应归属传统 Wiki、TeamWiki 还是 OKF 知识卷。
- 需要把开源工具（如 `teamai-cli`）的公开最佳实践以零泄露方式复用到私有业务知识卷。

## 症状/参数速查矩阵（7 维全维度机制对比）

| 对比维度 | `teamai-cli` TeamWiki（执行态代码知识图谱） | Google KC 编译的 OKF v0.3 Vault（规范态知识卷） |
| :--- | :--- | :--- |
| **定位与核心抽象** | **高频执行态上下文**：Agent Harness 配套代码知识库与短期记忆飞轮，服务编码现场快速理解模块与架构 | **低频规范态长程编译图谱**：不可变 `raw/` + 结构化编译 `wiki/`，构建可审计、厂商无关、人机双友好的权威知识包 |
| **主要输入源** | 业务源码仓库（`--dir`/`--from-repo`/`--from-org`）、MR 增量变更与配套 `learnings/` | 任意多源异构证据：PPTX/DOCX/PDF/XLSX、网页、会议转录、工程规范、代码仓文档等 |
| **分层与溯源架构** | 团队 Git 仓库下 `teamwiki/evidence/code/<slug>/` + `teamwiki/product/`（与 Harness 同库） | 严格 **4-Layer 编译栈**：Layer 0 `purpose.md` → Layer 1 不可变 `raw/`（SHA-256 溯源）→ Layer 2 `wiki/` → Layer 3 `index.md` / `log.md` / `GEMINI.md` |
| **关系图谱模型** | **代码与工程资源边**：代码自动边 `DEPENDS_ON` / `CONTAINS` / `IMPLEMENTS` + 资源边 `MAPS_TO` / `REFERENCES` / `SUPERSEDES` / `CONFLICTS_WITH` | **认识论语义边（OKF `x-kc-*`）**：`corroborates`（印证）、`complements`（互补）、`extends`（扩展）、`contradicts`（显式矛盾）、`supersedes`（替代） |
| **检索引擎与索引产物** | 本机落盘 `search-index.json`（不入 Git，`teamai pull` 增量重建，`Intl.Segmenter` BM25）+ 采纳投票置信度加权 | **纯内存无状态** stdlib Okapi BM25（零 `.sqlite` / 零落盘索引文件），支持 `--expand-hops 1` 沿 `x-kc-*` 展开 1 跳 |
| **信任与纠偏机制** | **活跃度/采纳反馈驱动**：`votes/<user>.yaml` 双重采纳置信度 + `maintenance` 归档与 `promote` 晋升 PR；代码靠 `Source freshness` 标新旧 | **单调信任 + 全局三态扫改**：`verified[].at >= generated.at` 人工盖章（`vault-lint --approve-human`）、`stale_after` 告警、`/vault-correct` 三态 CAS 全局扫改（历史记录字节锁定） |
| **消费与跨库复用** | 由 `teamai pull` 分发至 20+ 编程工具、由 `teamai-recall` 子 Agent 消费；靠 `teamai.yaml` `packages` / Role & Project Namespace 分层 | 本机/CI 零锁定消费 + 60 FPS 3D WebGL 图谱 + 可选 Opt-In MCP Server；跨卷通过 `vault-query --federated --patterns-path` + Fail-Closed DLP 门禁（`sanitize_check --strict`）联邦复用 |

## 消费受众定位：Agent-First vs. Human-First vs. 人机双消费

TeamWiki 并非 Confluence、飞书文档或 iWiki 那类面向人类精读的传统团队 Wiki；其第一消费者（Primary Consumer）是 **AI Agent**，人类是次级治理者与导览受益者。上游原件中的四项机制事实直接支撑这一判断：

1. **官方产品定义直指 Agent**：TeamAI 产品概览将包含 `teamwiki/` 的 **Team Context (beta)** 定义为「**Agent 能搜到团队记下的经验和代码结构**」；[^teamai-overview] 历史设计稿亦明确目标为让 AI 在工作时记住他人经验（*"so the AI remembers other people's experience while it works"*）。[^design-git-native-memory]
2. **分发与消费链路面向 Agent 运行时**：`teamai pull` 将 `teamai-recall` 子 Agent 与规则注入本地 20+ AI 编程工具的上下文中，使 Agent 在编码前自动检索；TeamWiki **不提供**面向人类精读的渐进学习门户或交互式图谱浏览器，仅提供给维护者查看健康度指标的 `teamai dashboard`（`/kb-report`）。[^teamai-knowledge][^teamai-overview]
3. **输出格式与排序飞轮面向机器消费**：`teamai recall` 输出压缩为 `File:`、`Related:`（最多 5 行双向关系）与 `Source freshness:` 状态行以节省上下文 Token；排序置信度由 **Agent 会话读取（tool upvote）与评分器判定采纳（judge upvote）**驱动，而非人类阅读量或人工点赞。[^teamai-knowledge]
4. **人类的次级治理与导览角色**：人类主要负责边界治理——审阅 `teamai codebase --reconcile --dry-run` 产出的 `MAPS_TO` 候选 PR、手工维护少量 `teamwiki/product/` 产品页、通过看板清理低质条目，以及在接手陌生代码仓时顺带借 `--deep-enrich` 生成的组件设计文档和序列图做快速导览。[^teamai-knowledge]

| 载体类型 | 第一消费者 | 人类角色 | Agent 角色 | 典型适合承载 |
| :--- | :--- | :--- | :--- | :--- |
| **传统团队 Wiki**（Confluence / 飞书 / iWiki） | **人类（Human-First）** | 编写、精读、评审 | 被动检索（易过时、缺结构化关系） | 会议纪要、PRD、临时方案讨论 |
| **TeamWiki**（`teamai-cli`） | **AI Agent（Agent-First）** | 治理、审 PR、顺带导览代码 | 编码现场主动 `recall` 注入上下文 | 代码模块地图、MR 增量结构、高频执行踩坑与 `rules/` |
| **OKF v0.3 / Google KC Wiki** | **人机双消费（Human × Agent Co-Native）** | 经 L1→L3 门户 / 3D 图谱学习，并用 `verified` 人工定责 | 经 `purpose.md` / `index.md` / BM25 + 1-hop `x-kc-*` 检索与跨源编译 | 长程组织/项目认知、架构与算法演进决策账本、实证基准结论 |

## 典型场景：核心算法与架构设计迭代的三层归属（工程实践建议）

> **认识论标注**：以下三层分工是基于 `teamai-cli` 与 OKF v0.3 各自物理机制推导出的**工程实践建议**（非 `teamai-cli` 或 Google Knowledge Compiler 官方强制规范）；其中涉及 `teamwiki/` 行为与置信度语义的约束均为 **官方一手机制事实**。[^teamai-knowledge]

当业务团队围绕核心检索排序、评分或架构模块（例如自研排序算法、核心引擎参数体系）进行持续迭代时，切忌将设计规格书直接托管在 `teamwiki/` 中，而应按职责拆分为三层单一权威：

```text
  [1. 源码仓 (Code + RFC/ADR + 回归评测)] ──► 算法公式、超参默认值与 CI 门禁的唯一真相
         │                                               │
   (定稿/发版归档 raw/)                       (MR 合入后 CI 自动增量提取)
         ▼                                               ▼
  [2. OKF v0.3 知识卷]                         [3. TeamAI (teamwiki/ + learnings/ + rules/)]
  • raw/ 留存定稿 RFC 与评测报告               • teamwiki/evidence/code/ 自动刷新模块依赖边
  • wiki/concepts/ 沉淀设计权衡与已知局限       • learnings/ 捕获调参、单测与回归踩坑
  • x-kc-supersedes / corroborates 演进链      • 高置信 (>=0.90) 晋升为 rules/ + MAPS_TO
  • /vault-correct 扫改 + verified 人工盖章     • 编码现场经 teamai recall 自动注入 Agent
```

| 迭代层级 | 单一权威载体 | 负责内容与核心机制 | 边界与原因（含上游机制事实） |
| :--- | :--- | :--- | :--- |
| **1. 算法设计与实现层** | **业务源码仓**（源码 + RFC/ADR + 评测基线） | 数学公式推导、超参默认值、消融实验设计与 CI 回归门禁 | 公式与常数必须随代码同 PR/同 commit 评审，脱离源码与基准测试极易失真 |
| **2. 规范态决策账本层** | **OKF v0.3 知识卷**（`raw/` + `wiki/`） | 归档定稿 RFC 与评测报告（`raw/`）；沉淀设计依据（Why）、边界局限、跨版本替代链（`x-kc-supersedes`）、实证锚定（`x-kc-corroborates`）、全局纠偏（`/vault-correct`）与 `verified` 人工背书 | 承载低频、跨版本的长程权威结论，而不充当开发期未定稿的草稿白板 |
| **3. 执行态现场上下文层** | **TeamAI 团队仓库**（`teamwiki/` + `learnings/` + `rules/`） | MR 合入后由 `teamai ci extract-mr` 自动更新 `teamwiki/evidence/code/` 依赖图；沉淀调参/测试摩擦为 `learnings/`，高置信（`>= 0.90`）晋升为 `rules/` 并通过 `MAPS_TO` 挂接到对应源码页供 Agent 编码前 `recall` | **不可作为算法设计上游主档**：① `teamwiki/evidence/code/` 是源码自动提取覆盖的下游视图；② `Source freshness: current` **仅表示源码未变，不代表文档正确**；③ Recall 置信度 `0–1` **仅衡量活跃度与采纳分，不代表事实正确性** [^teamai-knowledge] |

## 预防不变量
1. **按事实类别划分单一权威（不双向手工复制）**：执行态技能/规则/代码图谱的权威在 `teamai` 团队仓库；长程概念、架构综合与人审权威结论在 OKF 知识卷。另一侧只放只读引用或单向投影。
2. **公开净室与私有业务物理隔离**：`teamai-vault` 严格保持 100% 公开开源知识（通过 `sanitize_check --strict` 门禁），私有团队的 `manifest/roles.yaml`、`projects.yaml` 与内部服务名绝不进入本卷。
3. **晋升闭环衔接**：`teamai-cli` 捕获的高频 `learnings/` 达到晋升阈值（置信度 `>=0.90`）后，可同步提炼为 `teamai` 团队 `rules/`/`skills/`，其背后沉淀的通用架构模式再归档入 OKF 知识卷 `wiki/patterns/`。[^teamai-knowledge]

## 关联知识节点

- 核心概念：[Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](../synthesis/teamai-architecture-synthesis.md) · [TeamWiki 全生命周期实操与 CLI 速查指南](../synthesis/teamwiki-usage-and-cli-reference.md)

[^teamai-knowledge]: TeamAI Team Context Guide (`raw/teamai-guide-knowledge.md`).
[^teamai-overview]: TeamAI Product Overview (`raw/teamai-product-overview.md`).
[^design-git-native-memory]: Git-Native Memory System Design (`raw/teamai-design-git-native-memory.md`).
