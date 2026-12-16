---
title: "Git 原生团队记忆、Recall 排序与代码知识图谱"
type: concept
description: "解析 teamai-cli 的 Git 原生记忆架构：Intl.Segmenter BM25 检索、4 类资源关系边、双重采纳置信度公式、自动剪枝/晋升与 teamwiki 代码图谱。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - architecture/memory
  - depth/l2-operations
  - diataxis/explanation
status: stable
sources:
  - id: teamai-knowledge
    resource: "/raw/teamai-guide-knowledge.md"
    title: "TeamAI Knowledge & Team Context Guide (zh-CN)"
  - id: design-git-native-memory
    resource: "/raw/teamai-design-git-native-memory.md"
    title: "Git-Native Memory System Design"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases:
  - "Git-Native Memory"
  - "TeamWiki"
x-kc-complements:
  - "/wiki/concepts/three-layer-teamai-architecture.md"
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
  - "/wiki/patterns/teamai-vs-okf-vault-boundaries.md"
---

# 💡 Git 原生团队记忆、Recall 排序与代码知识图谱

## TL;DR
- **零数据库记忆飞轮**：Team Context 统一检索 `learnings/`、`teamwiki/` 代码知识图谱与团队文档；索引 `search-index.json` 仅存于本地并在 `teamai pull` 时增量重建（复用未变文件的解析与 `Intl.Segmenter` 分词结果），彻底避免 Git 冲突。[^teamai-knowledge][^design-git-native-memory]
- **摩擦驱动沉淀**：当会话中出现人工打断、工具拒绝或 AI 反复重试失败命令时，结束会自动触发 `teamai-share-learnings` 提议；近期已合入 MR 也会触发 `mrHint` 引导提炼。[^teamai-knowledge]
- **双重采纳置信度模型**：召回后由会话打开（tool 采纳）或 `teamai-adoption` 评审者判定（judge 采纳）按用户写入 `votes/<user>.yaml`，合成 `0–1` 活动置信度驱动排序、剪枝（`<0.15`）与晋升（`>=0.90`）。[^teamai-knowledge]
- **显式资源关系与代码图谱**：资源 frontmatter 支持 4 种可声明关系（`MAPS_TO`、`REFERENCES`、`SUPERSEDES`、`CONFLICTS_WITH`），`teamai import` 将源码仓库提取并富化写入 `<团队仓库>/teamwiki/evidence/code/<slug>/`。[^teamai-knowledge]

## 第一性原理与定义

团队经验沉淀的最大敌人是"高写入摩擦 + 检索无反馈导致知识腐烂"。TeamAI 借鉴 Hindsight 的 **Retain / Recall / Reflect** 思想，坚持 **Git-Native（无 PostgreSQL/向量库依赖）**，用"摩擦信号自动触发写入 + 真实采纳信号自动投票 + 阈值驱动自动归档与晋升"让团队记忆自我策展。[^design-git-native-memory][^teamai-knowledge]

## 核心机制（表/Mermaid）

```mermaid
flowchart LR
    F["会话摩擦 / 已合入 MR / 源码仓"] -->|"contribute / import"| G["Git 仓库<br/>learnings/ · teamwiki/ · votes/"]
    G -->|"teamai pull 增量重建"| IDX["本地 BM25 索引<br/>(Intl.Segmenter)"]
    IDX -->|"teamai recall"| R["命中结果 + Related 边<br/>(最多 5 条双向关系)"]
    R -->|"打开文档 / judge 采纳"| V["votes/<user>.yaml<br/>更新置信度 (0~1)"]
    V -->|"< 0.15"| P["maintenance --prune --archive"]
    V -->|">= 0.90 & >=5 upvote & >=2人 & >=14天"| PR["recall promote → PR 升格<br/>skills / rules / docs"]
```

### 双重采纳率与生命周期阈值

- **双重采纳率合成公式**（读取覆盖全量召回会话，评审者覆盖其余未打开会话）：[^teamai-knowledge]
  $$r = \frac{\text{tool\_upvotes}}{\text{recalled\_sessions}}, \quad j = \frac{\text{judge\_upvotes}}{\text{judge\_asked}}, \quad \text{ratio} = r + j \times (1 - r)$$
- **知识维护与晋升阈值**：

| 阶段 | CLI 命令 | 默认触发条件 | 动作与产物 |
| :--- | :--- | :--- | :--- |
| **低质归档** | `teamai recall maintenance --prune --archive` | 置信度 `< 0.15` | 归档长期未被采纳的陈旧 learning |
| **高召回低采纳改写** | `teamai recall maintenance --update-quality` | 总召回 `>= 5`、成员 `>= 2`、赞同 `<= 1` | 运行 `teamai-draft-learning-updates` 生成 `.draft.md`（改名为 `.md` 前不分发） |
| **成熟经验晋升** | `teamai recall promote <learningId>` | 置信度 `>= 0.90`、upvote `>= 5`、贡献者 `>= 2`、存在 `>= 14` 天 | 运行 `teamai-promote-learning` 改写为 `skills/`、`rules/` 或 `docs/` 并提 PR 评审 |

### 4 类可声明资源关系边（`related:`）
- `MAPS_TO`（描述对应 `teamwiki` 代码页，也可由规则 `paths:` glob 自动派生）、`REFERENCES`（任意资源，本地 Markdown 链接自动成为 `REFERENCES`）、`SUPERSEDES`、`CONFLICTS_WITH`（learning 与规则相左时显式声明）。`skill` 与 `teamwiki` 页面只能作被指向目标；代码间关系 `DEPENDS_ON`、`CONTAINS`、`IMPLEMENTS` 仅由代码图谱生成。[^teamai-knowledge]

## 实操约束与反例

- **默认关闭与环境变量强杀**：`recall` 默认关闭，需在 `teamai.yaml` 设置 `sharing.recall.enabled: true` 或执行 `teamai recall enable`。注意 `TEAMAI_RECALL_DISABLED=1` 会影响同一作用域内所有 shell 共用的文件——在设了该变量的 shell 里 `pull` 会删除整个作用域的 recall agent 与规则。[^teamai-knowledge]
- **并发导入互斥锁**：`teamai import --from-repo-list` 默认并发上限 3（`--concurrency <n>`），但同一 `teamwiki/` 目标目录同时只允许一个导入写入；中途暂停可 `resume` 的运行会持续持锁直到完成或 `cancel`。[^teamai-knowledge]
- **置信度语义误区**：置信度是 `0–1` 的**活跃度与采纳评分**，不是知识事实正确性的概率保证（正反馈与召回比值封顶为 1，防止刷票突破 30% 权重上限）。[^teamai-knowledge]

## 关联知识节点

- 源摘要：[Git 原生记忆与团队智能平台历史设计稿摘要](../sources/teamai-memory-and-intelligence-designs.md)
- 核心概念：[TeamAI 三层能力体系与双通道流转](three-layer-teamai-architecture.md) · [Workflow-First、默认评分器与自改进闭环](workflow-scorer-self-improvement-loop.md)
- 工程模式：[执行态 TeamWiki 与规范态 OKF 知识卷边界](../patterns/teamai-vs-okf-vault-boundaries.md)
- 顶层综合：[TeamWiki 实操速查与 Google Knowledge Compiler Wiki 全维度对比](../synthesis/teamwiki-usage-and-kc-comparison.md) · [TeamAI 架构全景综合与开放论题审计](../synthesis/teamai-architecture-synthesis.md)

[^teamai-knowledge]: TeamAI Team Context Guide (`raw/teamai-guide-knowledge.md`).
[^design-git-native-memory]: Git-Native Memory System Design (`raw/teamai-design-git-native-memory.md`).
