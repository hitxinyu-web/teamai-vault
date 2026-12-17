---
title: "TeamAI 架构全景综合与开放论题审计"
type: synthesis
description: "Tencent teamai-cli v0.22.0 全景架构图、历史设计稿与现行实现的 4 项演进审计，以及 purpose.md 三条开放论题的首轮验证结论。"
created: "2026-12-16"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/synthesis
  - depth/l3-principles
  - diataxis/explanation
status: stable
sources:
  - id: teamai-readme
    resource: "/raw/teamai-README.zh-CN.md"
    title: "TeamAI CLI README (zh-CN)"
  - id: teamai-agents-md
    resource: "/raw/teamai-AGENTS.md"
    title: "TeamAI CLI AGENTS.md"
  - id: design-git-native-memory
    resource: "/raw/teamai-design-git-native-memory.md"
    title: "Git-Native Memory System Design"
  - id: design-team-intelligence
    resource: "/raw/teamai-design-team-intelligence-platform.md"
    title: "Team Intelligence Platform Design"
  - id: teamai-self-improvement
    resource: "/raw/teamai-guide-self-improvement.md"
    title: "TeamAI Self-Improvement Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:35:00Z" }
aliases: []
x-kc-extends:
  - "/wiki/concepts/three-layer-teamai-architecture.md"
  - "/wiki/concepts/git-native-memory-and-recall.md"
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
  - "/wiki/concepts/step-runtime-protocol.md"
x-kc-complements:
  - "/wiki/patterns/teamai-vs-okf-vault-boundaries.md"
---

# 🔬 TeamAI 架构全景综合与开放论题审计

## TL;DR
- **一体化架构本质**：`teamai-cli v0.22.0` 不是单纯的 dotfiles 同步器，而是以 **Git 为唯一状态后端**、以 **Workflow-First 为执行内核**、以 **Step Runtime Protocol v1 为隔离边界** 的完整团队 AI 基础设施。[^teamai-readme][^teamai-agents-md]
- **四条核心工程不变量**：① 主干 PR 治理与孤儿分支遥测隔离；② 禁止工作流外直调 AI、所有质量裁决经由 Scorer；③ 零外置数据库的本地增量 BM25 + 无冲突分片投票；④ 面向 20+ AI 工具的诚实四级实证矩阵（`v/s/d/t`）。[^teamai-agents-md][^design-git-native-memory][^design-team-intelligence]
- **历史演进透明化**：通过 `x-kc-contradicts` 显式记录 2026-03 设计初稿与 v0.22.0 现行实现之间的 4 项关键转向（孤儿分支拆分、子 Agent 主动 Recall、内置 Dashboard、自改进回归 PR 闭环）。[^design-git-native-memory][^design-team-intelligence][^teamai-self-improvement]
- **三条开放论题持续验证通过**：全卷已覆盖 **26 份** SHA-256 锁定的公开原件与 **32 篇**结构化原子笔记（含 13 篇逐篇精编译源摘要与首轮试点最小化配置包），清晰界定了执行态 TeamWiki 与规范态 OKF 卷的分工边界，且全程通过净室三重 CI 门禁。

## 全景架构图（Mermaid）

```mermaid
flowchart TB
    subgraph Repo["团队 Git 仓库 (零外置数据库)"]
        MAIN["保护主干 main<br/>skills/ rules/ agents/ hooks/ mcp/<br/>workflows/ scorers/ benchmarks/ teamwiki/"]
        LRN["孤儿分支 teamai-learnings<br/>learnings/ · 晋升标记"]
        RPT["孤儿分支 teamai-reports<br/>stats/ · votes/ · scorer labels"]
    end

    subgraph Dev["开发者本机 / CI Runner"]
        CLI["teamai CLI (v0.22.0)<br/>Layered Resolution + Local BM25 Index"]
        TOOLS["20+ AI 工具生态<br/>Claude · Codex · Cursor · Antigravity · OpenCode ..."]
        RT["Step Runtime Protocol v1<br/>Host · Sandbox · T3 · Paseo"]
        DASH["teamai dashboard / digest / doctor"]
    end

    MAIN -->|"SessionStart hook → teamai pull"| CLI
    LRN -->|"增量重建 search-index.json"| CLI
    CLI -->|"按 Role/Project Namespace 投递"| TOOLS
    TOOLS -->|"摩擦提醒 / MR 提炼"| LRN
    TOOLS -->|"PostToolUse JSONL / 采纳投票"| RPT
    CLI -->|"Workflow-First 编排"| RT
    RPT -->|"digest --json (30天失败)"| CLI
    CLI -->|"self-improvement PR + 双臂回归证明"| MAIN
    RPT --> DASH
```

## 跨域对照与边界审计

### 历史设计稿（2026-03）vs. 现行实现（v0.22.0）演进审计

| 演进项 | 2026-03 初稿假设 | v0.22.0 实证现状 | 架构意义 |
| :--- | :--- | :--- | :--- |
| **分支拓扑** | `pushRepoDirectly()` 直推默认分支 | 拆分为 `teamai-reports` 与 `teamai-learnings` 孤儿分支 | 彻底隔离高频机器提交与人工规范评审主干 |
| **Recall 触发** | `SessionStart` 钩子自动 Recall | `teamai-recall` 子 Agent + 内置规则主动按需检索 | 降低无谓启动耗时，符合 Agent 等待预算纪律 |
| **可观测性** | 拒绝 Web UI（纯 CLI 输出） | 内置 `src/dashboard/` 与 `teamai dashboard` | 团队级 Scorer 一致率、采纳率与用量需要可视化聚合视图 |
| **Reflect 闭环** | 延期等待冷启动 | 落地为 `recall maintenance/promote` + `self-improvement` 回归 PR | 将"经验反思"升级为可自动验证的回归测试闭环 |

## 开放论题验证

1. **Thesis 1（大型 CLI 文档压缩效用）**：**持续验证通过**。上游 `Tencent/teamai-cli` 含 50+ 篇中英文文档与设计稿；本卷已将 **26 份**核心 `raw/` 原件（超 940 KB 原文）无损编译为 **32 篇**结构化 `wiki/` 笔记（含 13 篇逐篇无损精编译与每篇顶部的 `TL;DR` + 速查矩阵），使人类可沿 L1→L3 路线图快速建立完整心智模型并直接拷贝试点配置，Agent 可经 `index.md` + BM25 毫秒级精准定位。
2. **Thesis 2（执行态 TeamWiki 与规范态 OKF 边界）**：**首轮验证通过**。在 [执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界](../patterns/teamai-vs-okf-vault-boundaries.md) 中按事实类别划定单一权威：执行态 Harness 与短周期摩擦经验归 `teamai-cli`，长程多源编译、认识论图谱与人审主档归 OKF 知识卷。
3. **Thesis 3（跨卷联邦零基建复用）**：**本地三重门禁实测通过**。本卷 100% 采用公开开源原件、便携相对 `.md` 链接与 OKF v0.3 元数据，已通过 `vault-lint --strict` + 上游 OKF `validate.py` + `sanitize_check --strict` 零错误零泄露校验，可直接作为 `--patterns-path` 挂载复用。

## 关联知识节点

- 源摘要：[Benchmark、Dashboard、用量上报与评分器指南摘要](../sources/teamai-measurement-guides-summary.md) · [Distribution 分发机制指南精编译](../sources/teamai-guide-distribution-digest.md) · [Self-Improvement 指南精编译](../sources/teamai-guide-self-improvement-digest.md) · [Workflow 基础指南精编译](../sources/teamai-guide-workflow-digest.md) · [Sandbox 运行时指南精编译](../sources/teamai-guide-runtime-sandbox-digest.md) · [Git Providers 平台适配指南精编译](../sources/teamai-guide-providers-digest.md) · [Windows 钩子与长路径指南精编译](../sources/teamai-guide-windows-digest.md)
- 实体档案：[Tencent teamai-cli (v0.22.0)](../entities/teamai-cli.md) · [TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md)
- 核心概念：[TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md) · [分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md) · [Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [步骤运行时协议 v1](../concepts/step-runtime-protocol.md)
- 工程模式：[多工具投递路径与 Hook 等待边界](../patterns/multi-tool-delivery-and-hook-boundaries.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md) · [执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界](../patterns/teamai-vs-okf-vault-boundaries.md)
- 专题综合：[TeamAI 组织提效量化与多角色基线建立指南](teamai-effectiveness-measurement-and-baseline.md) · [TeamAI 权限治理与安全边界](teamai-permissions-and-security-boundaries.md) · [TeamWiki 全生命周期实操与 CLI 速查指南](teamwiki-usage-and-cli-reference.md)

[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^teamai-agents-md]: TeamAI CLI `AGENTS.md` (`raw/teamai-AGENTS.md`).
[^design-git-native-memory]: Git-Native Memory System Design (`raw/teamai-design-git-native-memory.md`).
[^design-team-intelligence]: Team Intelligence Platform Design (`raw/teamai-design-team-intelligence-platform.md`).
[^teamai-self-improvement]: TeamAI Self-Improvement Guide (`raw/teamai-guide-self-improvement.md`).
