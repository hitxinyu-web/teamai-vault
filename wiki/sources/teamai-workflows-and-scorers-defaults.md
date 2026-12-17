---
title: "默认工作流与默认评分器契约摘要"
type: source-summary
description: "workflows/README.zh-CN.md 与 scorers/README.zh-CN.md 摘要：默认工作流接口、invoke 权限分级、覆写校验、三大默认评分器与每日上限策略。"
created: "2026-12-16"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/workflows
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "d49532b7fb1fa7b41c5b47f4898954928ee5ccce3590ea57c418e0d0e5380a46"
sources:
  - id: teamai-workflows-readme
    resource: "/raw/teamai-workflows-README.md"
    title: "Default Workflows README (zh-CN)"
  - id: teamai-scorers-readme
    resource: "/raw/teamai-scorers-README.md"
    title: "Default Scorers README (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T03:15:00Z" }
aliases: []
x-kc-corroborates:
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
---

# 📥 默认工作流与默认评分器契约摘要

## TL;DR
- **文件即接口**：每个默认工作流（`<name>.yaml` 或 `<name>/WORKFLOW.yaml`）通过 `inputs:` / `outputs:` 声明契约，支持 `teamai workflow start <name> --describe` 自省。[^teamai-workflows-readme]
- **`invoke` 三级触发控制**：`allow`（生成 skill 且在 Claude Code / CodeBuddy 预批准启动命令）、`ask`（生成 skill 但需确认）、`deny`（不写 skill，仅允许 CLI 或父工作流调用）。[^teamai-workflows-readme]
- **三大内置默认评分器模板**：`scorers/README.zh-CN.md` 列出两项会话默认评分器（`teamai-routing.md` 评估每个团队 skill 是否按需精准加载；`teamai-adoption.md` 评估会话是否采纳了 recall 给出但未显式打开的文档，打开过则直接记入采纳），此外 `scorers.md` 与 `benchmarks.md` 指南还定义了第 3 个基准默认评分器 **`teamai-correctness.md`**（基于 `task.prompt` 与 `task.successCriteria` 评判基准任务正确性）。[^teamai-scorers-readme]
- **Fail-Closed 覆写校验**：团队可同名覆盖默认工作流与默认评分器，但若破坏 `teamai-score` 标签语义或引用未知模板变量，`teamai pull` 会告警并回退至内置版本。[^teamai-workflows-readme][^teamai-scorers-readme]

## 核心条款与要点

- **工作流 AI 工具解析优先级**（步骤未写 `tool:` 或 `agent:` 时）：`--tools default=<tool>` → `TEAMAI_AI_TOOL` → `workflows.tools.default` → scope `ai.tool` → `~/.teamai/config.yaml` `ai.tool` → 无工具则步骤失败（绝不隐式猜测）。[^teamai-workflows-readme]
- **默认评分器模板约束**：
  - `teamai-routing.md` 提供变量 `skill.name`，生成问题 `teamai:routing:<skill>`（或含命名空间）。[^teamai-scorers-readme]
  - `teamai-adoption.md` 提供变量 `doc.id`、`doc.path`、`doc.file`，生成问题 `teamai:adoption:<hash>`；同一默认评分器在单次会话的多个问题共用一次评审者启动以节省成本。[^teamai-scorers-readme]
  - `teamai-correctness.md`（见 [Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) 与 [Scorers 指南精编译](teamai-guide-scorers-digest.md)）提供变量 `task.prompt`、`task.successCriteria`，用于基准任务正确性评判（默认 `correct`/`incorrect` 且不读转录）。
  - 修改评分标准后会自动生成新的评分标准哈希，看板将新旧标签分开统计，防止指标漂移。所有默认评分器覆写都须保持为扁平 `.md` 文件（禁止目录），且 frontmatter 中的 `{{ ... }}` 须放入双引号字符串。[^teamai-scorers-readme]
- **多层级评分策略收敛**：`scorers/scoring.yaml` 与 `scorers/<namespace>/scoring.yaml` 控制 `sessions.{attended,unattended}`（`off`/`ask`/`auto`）、`skill_routing`、`recall_adoption` 与 `daily_limit`；两个命名空间冲突时取**更严格**的值；本机全局 `~/.teamai/config.yaml` 只能收紧而不能开启评判。[^teamai-scorers-readme]

## 关联知识节点

- 核心概念：[Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md)
- 源摘要：[TeamAI CLI 工程契约与架构红线摘要 (AGENTS.md)](teamai-engineering-contract.md) · [Benchmark、Dashboard、用量上报与评分器指南摘要](teamai-measurement-guides-summary.md) · [Scorers 指南精编译](teamai-guide-scorers-digest.md) · [Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [Workflow 基础指南精编译](teamai-guide-workflow-digest.md) · [Workflow 进阶指南精编译](teamai-guide-workflow-advanced-digest.md)
- 顶层综合：[TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)

[^teamai-workflows-readme]: TeamAI Default Workflows README (`raw/teamai-workflows-README.md`).
[^teamai-scorers-readme]: TeamAI Default Scorers README (`raw/teamai-scorers-README.md`).
