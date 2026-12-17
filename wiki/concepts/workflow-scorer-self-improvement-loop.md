---
title: "Workflow-First、默认评分器与自改进闭环"
type: concept
description: "解析 teamai-cli 的 Workflow-First 架构、默认评分器（teamai-routing / teamai-adoption）与 self-improvement 自动生成回归 PR 并交叉证明的闭环机制。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - architecture/workflows
  - architecture/self-improvement
  - depth/l2-operations
  - diataxis/explanation
status: stable
sources:
  - id: teamai-self-improvement
    resource: "/raw/teamai-guide-self-improvement.md"
    title: "TeamAI Self-Improvement Guide (zh-CN)"
  - id: teamai-workflows-readme
    resource: "/raw/teamai-workflows-README.md"
    title: "Default Workflows README (zh-CN)"
  - id: teamai-scorers-readme
    resource: "/raw/teamai-scorers-README.md"
    title: "Default Scorers README (zh-CN)"
  - id: teamai-agents-md
    resource: "/raw/teamai-AGENTS.md"
    title: "TeamAI CLI AGENTS.md"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases:
  - "Self-Improvement Loop"
x-kc-complements:
  - "/wiki/concepts/three-layer-teamai-architecture.md"
  - "/wiki/concepts/step-runtime-protocol.md"
  - "/wiki/concepts/git-native-memory-and-recall.md"
---

# 💡 Workflow-First、默认评分器与自改进闭环

## TL;DR
- **Workflow-First 统一编排**：`teamai-cli` 禁止在工作流之外直调 AI（`teamai/launch-through-workflows` lint 门禁）；分享经验、代码导入、评分、基准测试与自改进均封装为团队可覆写的默认 YAML 工作流。[^teamai-agents-md][^teamai-workflows-readme]
- **评分器是唯一质量裁决者**：已结束会话按 `scorers/scoring.yaml` 与 `daily_limit` 触发 `teamai-routing`（技能路由精准度）与 `teamai-adoption`（Recall 隐式采纳）评判，并与人工标注计算 **Judge-Human 一致率**（`agreement`）。[^teamai-scorers-readme][^teamai-self-improvement]
- **自改进两阶段流水线**：`teamai self-improvement run <scorer>` 先经 `plan`（读取 `digest --json` 过去 30 天可复现失败）过滤已覆盖任务，满足阈值（默认 `>=2` 个新失败，或已有未合入提案且再多 `>=1` 个）后在独立克隆运行 `improve`，同时修改 Harness 资源并追加回归任务，自动提 PR。[^teamai-self-improvement]
- **跨工具双臂回归证明**：PR 上的 CI 任务运行 `teamai benchmark run regressions --sandbox`，对 `matrix: { tool: [claude, codex], team: [main, pulled] }` 执行 3 次重复实测并回写 PR 正文对照表，证明"修好了新失败且未弄坏旧回归"。[^teamai-self-improvement]

## 第一性原理与定义

传统团队在 AI 频繁犯错时，往往靠个人口头抱怨或临时改一段 Prompt，既缺乏失败归档也无法验证修改是否跨工具、跨回归集有效。`teamai-cli` 把 **Harness 改进工程化为标准 TDD 回归闭环**：真实生产会话失败（由 Scorer 捕获）→ 自动沉淀为带 `startingCommit` 的回归任务 YAML → 自动提出 Harness 修改 PR → CI 多工具双臂矩阵实证通过后再合并。[^teamai-self-improvement]

## 核心机制（表/Mermaid）

```mermaid
flowchart TD
    S["已结束会话 / 工作流 Pass"] -->|"teamai-score"| R["teamai-reports<br/>失败标签 + startingCommit"]
    R -->|"周一定时 / 手动触发"| P["plan: teamai digest --json<br/>过滤已覆盖与 dirty 失败"]
    P -->|"failures >= 2<br/>(或 hasProposal && >=1)"| IMP["improve (沙箱全新克隆)<br/>修改 skills/rules + 写回归任务 YAML"]
    IMP -->|"deliver: pr"| PR["PR: teamai/self-improvement/<scorer>"]
    PR -->|"CI regressions.yml"| BM["benchmark run regressions --sandbox<br/>team: [main, pulled] × tool: [claude, codex]"]
    BM -->|"gh pr edit 回写对照表 + 一致率"| REV["人工审阅并合并至 main"]
```

### 自改进关键数据结构与门禁对照

| 环节 | 核心契约 / 约束 | 失败或拒收行为 |
| :--- | :--- | :--- |
| **`digest --json` 起点校验** | 仅接纳带有效 `start.commit` 的失败 | 开始时工作区有未提交修改标记 `refused: tracked_changes`；无开始记录标记 `refused: not_recorded` |
| **幂等去重** | 回归任务 `source:` 指向 `{platform, sessionId}` 或 `{runId, step, pass}` | 已在默认分支或提案分支有任务覆盖的失败自动跳过，重复运行不刷 PR |
| **提案分支安全护栏** | 禁止修改 pull 管辖目录外文件、符号链接、无效工作流/评分器 | 违规时 `improve` 以 `push_failed` 终止，**什么也不推送** |
| **分支冲突与并发保护** | 合并默认分支或检测队友推送 | 冲突报 `merge_conflict`；运行期间队友先推送报 `push_failed` 不覆盖 |
| **Judge-Human 一致率** | `paired` / `agree` / `judgePassedHumanFailed` / `judgeFailedHumanPassed` | 仅作可信度参考指标回写 PR，**不自动阻断合并** |

## 实操约束与反例

- **单次失败不触发改进**：默认 `improve` 的 `if` 表达式要求至少 2 次独立失败，防止为偶发噪声过拟合 Harness；团队若需降为 1 次，可复制 `teamai-self-improvement.yaml` 至团队仓库 `workflows/` 覆写该条件。[^teamai-self-improvement]
- **前置套件必须先存在于默认分支**：`benchmarks/regressions/SUITE.yaml` 必须先合并进团队默认分支，自改进运行只会向默认分支已有的套件追加任务文件。[^teamai-self-improvement]
- **无沙箱不自动改文件**：`improve` 步骤需要 `--sandbox` 声明用完即弃的 CI Runner，避免在开发者本机未经确认修改文件。[^teamai-self-improvement]

## 关联知识节点

- 源摘要：[默认工作流与默认评分器契约摘要](../sources/teamai-workflows-and-scorers-defaults.md) · [Benchmark、Dashboard、用量上报与评分器指南摘要](../sources/teamai-measurement-guides-summary.md) · [Self-Improvement 指南精编译](../sources/teamai-guide-self-improvement-digest.md) · [Workflow 基础指南精编译](../sources/teamai-guide-workflow-digest.md) · [Workflow 进阶指南精编译](../sources/teamai-guide-workflow-advanced-digest.md) · [TeamAI CLI 工程契约与架构红线摘要 (AGENTS.md)](../sources/teamai-engineering-contract.md)
- 核心概念：[步骤运行时协议 v1](step-runtime-protocol.md) · [Git 原生团队记忆、Recall 排序与代码知识图谱](git-native-memory-and-recall.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](../synthesis/teamai-architecture-synthesis.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md)

[^teamai-agents-md]: TeamAI CLI `AGENTS.md` (`raw/teamai-AGENTS.md`).
[^teamai-workflows-readme]: TeamAI Default Workflows README (`raw/teamai-workflows-README.md`).
[^teamai-scorers-readme]: TeamAI Default Scorers README (`raw/teamai-scorers-README.md`).
[^teamai-self-improvement]: TeamAI Self-Improvement Guide (`raw/teamai-guide-self-improvement.md`).
