---
title: "TeamAI CLI 工程契约与架构红线摘要 (AGENTS.md)"
type: source-summary
description: "上游 AGENTS.md 核心工程原则摘要：Workflow-First、禁止工作流外直调 AI、Scorer 唯一评判、Hit Every Surface 与 Verify World 隔离测试。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - engineering/governance
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "fa173cd5ec5f80fddc55b4b4c04c6e6d835cbaf472b33db0314e6cdadb90cd17"
sources:
  - id: teamai-agents-md
    resource: "/raw/teamai-AGENTS.md"
    title: "TeamAI CLI Repository AGENTS.md"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases: []
x-kc-corroborates:
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
  - "/wiki/patterns/multi-tool-delivery-and-hook-boundaries.md"
---

# 📥 TeamAI CLI 工程契约与架构红线摘要 (`AGENTS.md`)

## TL;DR
- **Workflow-First 铁律**：任何编排 AI 工作的特性都必须是默认工作流（`workflows/<name>.yaml`），CLI 命令只是启动该工作流的快捷方式；团队可通过同名文件覆写步骤、提示词与阈值。[^teamai-agents-md]
- **禁止工作流外直调 AI**：自定义 lint 规则 `teamai/launch-through-workflows` 机械禁止在 `src/workflow/` 之外导入 AI 启动器；所有对 AI 产出的评判必须经由 `teamai-score` 与默认评分器。[^teamai-agents-md]
- **复杂度隔离在工具边界**：工具差异集中在 `TOOLS` 表中，`teamai/tool-facts` 禁止共享代码出现散落的工具判断；Hook 与 Pull 等待成本按"进程数预算"而非耗时墙钟度量。[^teamai-agents-md]
- **Verify World 隔离验证**：运行时改动严禁直接污染本机 `HOME`，必须在 `npm run verify:world` 干净环境中执行端到端真实 CLI 验证。[^teamai-agents-md]

## 核心条款与要点

- **六大架构纪律**：
  1. **奥卡姆剃刀**：克制新增顶层 CLI 命令，优先复用现有命令或选项。[^teamai-agents-md]
  2. **默认层可覆写**：`skills/`、`skill-data/`、`rules/`、`agents/`、`hooks/`、`workflows/`、`scorers/` 构成默认层，团队仓库可按同名替换；代码只保留不可破坏的契约（输入输出与拒收规则）。[^teamai-agents-md]
  3. **可组合工作流**：工作流须支持作为 `workflow:` 子步骤被其他工作流复用，不得假设自己是根运行（如 `teamai-share-session` 组合调用 `teamai-score`）。[^teamai-agents-md]
  4. **CLI 输出全英文**：生产代码与 CLI 用户输出严格英文；文档采用 `docs/guide/<page>.md` 与 `zh-CN/` 双语配对，参考文档与工具矩阵由 `node scripts/check-docs.mjs --write` 自动生成。[^teamai-agents-md]
  5. **上下文与等待预算 CI 门禁**：CI 对比 `main` 报告常驻上下文增长、渐进披露文本变化，以及首次/二次运行中 Hook/Pull 令 Agent 等待的子进程数。[^teamai-agents-md]
  6. **Hit Every Surface 11 维检查表**：提交前逐项核对 Tools、Driver/Runtime、Scopes（user/workspace）、Team Repo Modes（git/http/self）、Checkouts（worktree/submodule/children/bare）、Layers、Entry Points、Reverse States（`uninstall` 对称清理）、Runs（首次 vs 二次缓存）、OS（Windows 子集）与 Docs/`skill-data/`。[^teamai-agents-md]
- **三大自伤陷阱（Ways to hurt yourself）**：直接对真实 `HOME` 跑 `init`/`pull`；未重建 world 导致测了旧构建；环境变量（`CLAUDE_CONFIG_DIR`、`CODEX_HOME`、`TEAMAI_*`）泄漏出手工沙箱。[^teamai-agents-md]

## 关联知识节点

- 核心概念：[Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [步骤运行时协议 v1](../concepts/step-runtime-protocol.md)
- 工程模式：[多工具投递路径与 Hook 等待边界](../patterns/multi-tool-delivery-and-hook-boundaries.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)

[^teamai-agents-md]: TeamAI CLI `AGENTS.md` (`raw/teamai-AGENTS.md`).
