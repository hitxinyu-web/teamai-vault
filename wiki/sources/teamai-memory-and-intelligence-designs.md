---
title: "Git 原生记忆与团队智能平台历史设计稿摘要"
type: source-summary
description: "docs/designs/git-native-memory.md 与 team-intelligence-platform.md 一手设计脉络，及相对现行 v0.22.0 实现的 4 项架构演进差异。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - architecture/memory
  - depth/l3-principles
  - diataxis/reference
status: stable
source_sha256: "dc6ddbdd963e0636c08fe2fdb558f25091d0321743a8aeb4401675c4bcf5dd17"
sources:
  - id: design-git-native-memory
    resource: "/raw/teamai-design-git-native-memory.md"
    title: "Git-Native Memory System Design (2026-03)"
  - id: design-team-intelligence
    resource: "/raw/teamai-design-team-intelligence-platform.md"
    title: "Team Intelligence Platform Design (2026-03)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases: []
x-kc-extends:
  - "/wiki/concepts/git-native-memory-and-recall.md"
x-kc-contradicts:
  - "/wiki/concepts/three-layer-teamai-architecture.md"
---

# 📥 Git 原生记忆与团队智能平台历史设计稿摘要

## TL;DR
- 两份 2026 年 3 月历史设计稿奠定了 `teamai-cli` 从"文件同步 CLI"演进为"团队记忆与智能平台"的第一性原理。[^design-git-native-memory][^design-team-intelligence]
- **Git 原生记忆**：借鉴 Hindsight 的 **Retain / Recall / Reflect** 三层模型，刻意拒绝 PostgreSQL/向量库，用 Git 仓库 + 本地 `Intl.Segmenter` BM25 索引 + 按用户分片 YAML 投票构成无冲突知识飞轮。[^design-git-native-memory]
- **团队智能平台**：确立 "Collect-then-summarize" 采集哲学（Stop Hook 不直调 LLM）、`PostToolUse` JSONL 技能用量追踪、双维度健康分（usage 0–60 + freshness 0–40）与 5 秒上报超时不阻塞原则。[^design-team-intelligence]
- **关键历史演进差异（显式漂移）**：两份初稿中"直推主干分支"、"SessionStart 自动 Recall"与"不需要 Web Dashboard"均已被现行 v0.22.0 推翻（改为孤儿分支 `teamai-reports`/`teamai-learnings`、`teamai-recall` 子 Agent 主动检索、内置 `teamai dashboard` Web UI）。[^design-git-native-memory][^design-team-intelligence]

## 核心条款与要点

- **知识飞轮（Git-Native Memory）**：`write → index → search → vote → rank → better search`。本地索引 `search-index.json` 永不入库，每次 `teamai pull` 重建以彻底消除合并冲突；投票按 `votes/<user>.yaml` 隔离写入并在 pull 时聚合。[^design-git-native-memory]
- **用量与会话并发安全设计（Team Intelligence Platform）**：
  - 按作用域拆分用量日志（项目级 `<dataHome>/usage.jsonl` vs. 用户级 `~/.teamai/user-usage.jsonl`），上报确认后截断保留最近 5,000 条，且截断严格发生在清理之后防止误删未上报事件。[^design-team-intelligence]
  - 锁竞争降级：Hook 250ms 内拿不到 `<usage>.lock` 时以 `O_EXCL` 写 `*.pending-<id>.jsonl`（权限 `0600`），由下一任锁持有者合并，避免阻塞 Agent。[^design-team-intelligence]
- **历史设计 vs. v0.22.0 现行实现对照（4 项已覆写决策）**：

| 维度 | 2026-03 设计初稿 | v0.22.0 现行实现 |
| :--- | :--- | :--- |
| 上报/经验推送分支 | `pushRepoDirectly()` 直推默认分支 | 拆分为孤儿分支 `teamai-reports` 与 `teamai-learnings`（via `branch-worktree.ts`） |
| Recall 触发机制 | SessionStart 自动 Recall | 改为 `teamai-recall` 子 Agent + 内置规则主动检索 |
| 可视化看板 | 明确列为 NOT in Scope（不做 Web UI） | 已内置 `src/dashboard/` 与 `teamai dashboard` |
| Reflect 层 | 延期（冷启动需 20+ 条 learnings） | 演进为 `recall maintenance --update-quality` / `promote` 与 `self-improvement` 闭环 |

## 关联知识节点

- 核心概念：[Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](../synthesis/teamai-architecture-synthesis.md)

[^design-git-native-memory]: Git-Native Memory System Design (`raw/teamai-design-git-native-memory.md`).
[^design-team-intelligence]: Team Intelligence Platform Design (`raw/teamai-design-team-intelligence-platform.md`).
