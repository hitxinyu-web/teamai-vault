---
title: "TeamAI 三层能力体系与双通道流转"
type: concept
description: "解析 TeamAI 的 Team Execution、Team Context 与 Team Improvement 三层架构，以及 PR 保护主干与孤儿分支上报的双通道数据流。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - architecture/layers
  - depth/l1-quickstart
  - diataxis/explanation
status: stable
sources:
  - id: teamai-overview
    resource: "/raw/teamai-product-overview.md"
    title: "TeamAI Product Overview (zh-CN)"
  - id: teamai-readme
    resource: "/raw/teamai-README.zh-CN.md"
    title: "TeamAI CLI README (zh-CN)"
  - id: design-team-intelligence
    resource: "/raw/teamai-design-team-intelligence-platform.md"
    title: "Team Intelligence Platform Design"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases:
  - "Three-Layer TeamAI Architecture"
x-kc-extends:
  - "/wiki/entities/teamai-cli.md"
x-kc-complements:
  - "/wiki/concepts/layered-distribution-and-scopes.md"
  - "/wiki/concepts/git-native-memory-and-recall.md"
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
---

# 💡 TeamAI 三层能力体系与双通道流转

## TL;DR
- TeamAI 以 Git 仓库为底座构建三层递进能力：**Team Execution（执行层）**、**Team Context（上下文层，beta）** 与 **Team Improvement（改进层，beta）**，形成"标准化执行 → 沉淀经验 → 量化评测与自改进"闭环。[^teamai-overview][^teamai-readme]
- 仓库写入严格拆分为**双通道**：规范资产（skills/rules/agents/workflows 等）走 **`teamai push` → 评审分支 → PR 合并保护主干**；高频遥测与经验（用量统计、投票、learnings）走**独立孤儿分支**（`teamai-reports` 与 `teamai-learnings`），避免污染主干提交历史。[^teamai-overview][^design-team-intelligence]
- 下发侧由 AI 工具的 `SessionStart` Hook 自动触发 `teamai pull`，把主干规范资源、命名空间配置与本地重建的 Recall 索引无感同步到每台开发机。[^teamai-overview]

## 第一性原理与定义

单兵使用 AI 编程工具时，Prompt、Skill、踩坑经验与评测标准散落在个人本机，既无法跨工具（Claude Code / Codex / Cursor / Antigravity）复用，也无法随团队演进形成复利。TeamAI 的核心抽象是将 **Agent Harness（技能、规则、文化、Hook、MCP、工作流）视为与业务代码同等的一等 Git 资产**，再用三层闭环完成资产的生产、消费与自我演化。[^teamai-readme][^teamai-overview]

## 核心机制（表/Mermaid）

```mermaid
flowchart TD
    subgraph L1["Layer 1: Team Execution (稳定)"]
        E1["skills · rules · culture · agents<br/>hooks · mcp · workflows · env · models"]
    end
    subgraph L2["Layer 2: Team Context (beta)"]
        C1["learnings/ · teamwiki/ · votes/"]
        C2["本地 Intl.Segmenter BM25 索引<br/>teamai recall 主动检索"]
        C1 --> C2
    end
    subgraph L3["Layer 3: Team Improvement (beta)"]
        I1["usage.jsonl · sessions · scorers"]
        I2["benchmarks · self-improvement PR"]
        I1 --> I2
    end

    L1 -->|"SessionStart hook → teamai pull"| L2
    L2 -->|"摩擦提醒 / MR 提炼 / 采纳投票"| L3
    L3 -.->|"回归验证通过后合并 PR 更新 Harness"| L1
```

### 双通道 Git 分支流转对照

| 通道 | 目标分支 | 写入方式 | 承载资产 | 设计目的 |
| :--- | :--- | :--- | :--- | :--- |
| **规范治理通道** | 默认保护主干（`main`） | `teamai push` → 分支 + PR 人工评审 | `skills/`、`rules/`、`claudemd/`、`agents/`、`hooks/`、`mcp/`、`workflows/`、`scorers/`、`benchmarks/`、`docs/`、`teamwiki/` | 防止未经评审的 Prompt/Hook/MCP 破坏全员环境 |
| **经验沉淀通道** | 孤儿分支 `teamai-learnings` | `branch-worktree.ts` 经独立 worktree 自动推送 | `learnings/`、晋升标记 | 低摩擦沉淀个人踩坑，成熟后再通过 `recall promote` 走 PR 升格主干 |
| **遥测上报通道** | 孤儿分支 `teamai-reports` | `teamai pull` 附带批量上报（5s 超时不阻塞） | `stats/<user>.yaml`、投票 `votes/`、评分标签、成员注册 | 零 MR 噪音，不打断开发流 |

## 实操约束与反例

- **反例（历史初稿已废弃）**：早期设计曾通过 `pushRepoDirectly()` 将统计与 learnings 直推默认主干分支，已在 `#484/#485` 改为孤儿分支 worktree 写入；若团队仍误将主干保护关闭允许直推，会丧失 Harness 变更审计边界。[^design-team-intelligence]
- **渐进开启原则**：`Team Context` 的 `recall` 默认关闭，团队可在开启前先通过已合入 MR 提示（`mrHint`）与 `teamai import --from-repo` 冷启动积累知识。[^teamai-overview]

## 关联知识节点

- 实体档案：[Tencent teamai-cli (v0.22.0)](../entities/teamai-cli.md)
- 源摘要：[TeamAI CLI README、产品概览与 package.json 摘要](../sources/teamai-readme-and-overview.md) · [Git 原生记忆与团队智能平台历史设计稿摘要](../sources/teamai-memory-and-intelligence-designs.md)
- 深度展开：[分层分发、作用域与版本固定](layered-distribution-and-scopes.md) · [Git 原生团队记忆、Recall 排序与代码知识图谱](git-native-memory-and-recall.md) · [Workflow-First、默认评分器与自改进闭环](workflow-scorer-self-improvement-loop.md)

[^teamai-overview]: TeamAI Product Overview (`raw/teamai-product-overview.md`).
[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^design-team-intelligence]: Team Intelligence Platform Design (`raw/teamai-design-team-intelligence-platform.md`).
