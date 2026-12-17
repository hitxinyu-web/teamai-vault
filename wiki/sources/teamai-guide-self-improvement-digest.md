---
title: "Self-Improvement 指南精编译（失败筛选、回归 PR 证明与拒绝原因矩阵）"
type: source-summary
description: "raw/teamai-guide-self-improvement.md（300 行）逐行精编译：self-improvement run 与 <!-- teamai:regressions --> PR 证明、digest --json 30 天结构、三文件 CI 搭建、阈值覆写与 6 类 refused 原因。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/self-improvement
  - architecture/measurement
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "bdc27eef5bab3aefb95dceae0586aa294c73e1131e387881f6188f83abf9a28f"
sources:
  - id: teamai-self-improvement
    resource: "/raw/teamai-guide-self-improvement.md"
    title: "TeamAI Self-Improvement Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:20:00Z" }
aliases:
  - "TeamAI Self-Improvement Guide Digest"
  - "Regression PR Proof"
x-kc-extends:
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
x-kc-corroborates:
  - "/wiki/sources/teamai-guide-benchmarks-digest.md"
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
---

# 📥 Self-Improvement 指南精编译（失败筛选、回归 PR 证明与拒绝原因矩阵）

## TL;DR
- **自动化回归 PR 闭环与证据锚点**：`teamai self-improvement run <scorer> --tools default=claude --sandbox [--suite <dir>]` 启动 `teamai-self-improvement` 工作流，读取最近 30 天失败并生成改动 Harness + 回归任务的 PR；CI 回归任务使用 `gh pr edit` 将跨工具 `*-main` vs. `*-pulled` 矩阵及 Judge-Human 一致率写回 `<!-- teamai:regressions -->` 标记间（一致率**从不阻断合并**，不报 token 的工具显示 `unknown` 而非 `0`）。[^teamai-self-improvement]
- **`digest --json` 精确数据结构与幂等去重**：仅读取 `teamai-reports` 近 30 天标签（待推送标签须开启用量上报并 `score --push`），返回 `{"data":{"window","scorers","failures"}}`；`failures[]` 每对象/评分器/评审者仅取最新一条（绝不含推理/prompt/转录/Benchmark 标签），通过回归任务 `source` 字段实现重复运行不刷 PR。[^teamai-self-improvement]
- **三文件 GitHub 搭建与 `jq -e` 硬门禁**：须预先向默认分支合入不含任务的 `benchmarks/regressions/SUITE.yaml`（`team: [main, pulled]`），并配置 `.github/workflows/self-improvement.yml`（周一 06:00）与 `.github/workflows/regressions.yml`（**严禁加 `paths:` 过滤**以免 GitHub 必需检查挂起），通过 `jq -e` 校验 `invalid == 0`、`not_run == 0`、所有工具成对且 `to.passed / to.planned >= from.passed / from.planned`。[^teamai-self-improvement]
- **提案分支安全护栏与 6 类不可用失败**：默认触发阈值为 `failures >= 2 || (failures >= 1 && hasProposal)`（可覆写 `workflows/teamai-self-improvement.yaml` 改为 `>= 1`）；修改 `pull` 外目录、软链、孤儿 benchmark 或破坏主干已接受契约时 `improve` 以 `push_failed` 零推送中止；`tracked_changes`、`not_recorded`、`not_in_checkout`、`covered` 与 Benchmark trial 均不纳入候选。[^teamai-self-improvement]

---

## 核心条款与要点

### 1. 端到端闭环、`digest --json` 数据结构与 PR 回写契约

- **驱动解析与套件参数**：`self-improvement run` 依次读取 `--driver` → `workflows.driver` → `local` 驱动；`--suite` 可切换非默认套件（如 `--suite benchmarks/web/regressions`）。[^teamai-self-improvement]
- **PR 正文回写契约**：
  - `regressions.yml` 运行 `teamai pull --team-ref "$HEAD_REF"` 与 `teamai benchmark run regressions --sandbox > done.json`，将 `<!-- teamai:regressions -->...<!-- /teamai:regressions -->` 写入 PR 正文并保留其余正文。
  - 自改进 PR 一致率表仅列该 PR 针对的评分器，人工 PR 列出全部评分器；`agreed` 仅作可信度参考，永不阻断合并。[^teamai-self-improvement]
- **`teamai digest --json` 30 天信封**：
  - `scorers[].cohorts[]`：按评分标准版本、来源、运行模式、评审者拆分，含 `agreement`（`handLabelled`、`paired`、`agree`、`judgePassedHumanFailed`、`judgeFailedHumanPassed`）。
  - `failures[]`：`failure.subject` 为 `{ platform, sessionId }` 或 `{ runId, step, pass }`；`start` 为 `{ "commit" }`、`{ "refused": "tracked_changes" }` 或 `{ "refused": "not_recorded" }`；`learnings[]`（仅会话有）含 `id` 与本机可读 `path`。
  - 回归任务 `source` 须精确匹配：`{ platform: ..., sessionId: ... }` 或 `{ runId: ..., step: ..., pass: ... }`。[^teamai-self-improvement]

---

### 2. 三文件 GitHub 搭建契约与 `jq -e` 严格校验门禁

| 必需文件（均在团队仓） | 核心要求与易踩红线 |
| :--- | :--- |
| **`benchmarks/regressions/SUITE.yaml`** | `matrix: { tool: [claude, codex], team: [main, pulled] }`、`repetitions: 3`、`timeout: 2h`；**必须先合入默认分支**（自改进仅向默认分支已有的套件写任务） |
| **`.github/workflows/self-improvement.yml`** | `TEAM_TOKEN` 推提案分支、`PROJECT_READ_TOKEN` 克隆套件仓；`--tools default=claude --sandbox` 允许无询问改文件 |
| **`.github/workflows/regressions.yml`** | 监听 `pull_request` 且**严禁配置 `paths:` 过滤**（否则未命中路径的 PR 会永久卡在必需检查等待）；用 `jq -e` 断言：`(invalid | length) == 0`、`all(not_run == 0)`、每个运行工具均具备 `main`→`pulled` 配对、且所有配对任务满足 `.to.passed * .from.planned >= .from.passed * .to.planned` |

---

### 3. 阈值覆写、提案分支处置与 6 类不可用失败

- **阈值覆写与 Dashboard 联动**：复制内置 `workflows/teamai-self-improvement.yaml` 至团队仓库 `workflows/`（须保留 `scorer` 与 `suite` 输入，可用 `teamai list workflows` 查看生效版），修改 `improve.if` 后 Dashboard 自我改进页会同步按同一表达式判定评分器是否可运行。[^teamai-self-improvement]
- **提案分支 `origin` 5 种状态处置**：
  1. 与默认分支冲突 → `improve` 事前报 `merge_conflict`。
  2. 运行期间队友抢先推送 → 报 `push_failed`，不覆盖队友提交。
  3. Agent 改了 `pull` 外目录（`self` 模式 `.teamai/` 外）、软链、无归属套件的 benchmark 文件，或破坏主干原本接受的工作流/评分器/套件 → `improve` 逐个列出文件并报 **`push_failed`，什么也不推送**。
  4. PR 被 squash 合并但分支保留且内容同主干 → 什么也不推、不开 PR。
  5. PR 未合并关闭且分支保留 → 续用分支并在有新失败时重开 PR（放弃提案须关闭 PR 时一并删分支）。[^teamai-self-improvement]
- **失败不可用的 6 种情形（`plan` `refused` 矩阵）**：

| 失败来源 / 状态 | 是否生成回归任务 | 原因 / `why` 码 |
| :--- | :---: | :--- |
| 来自套件仓库干净 commit | **会** | 可复现精确起点 |
| 开始时工作区有已跟踪修改 | 不会 | `tracked_changes`（无对应 commit） |
| 无开始记录（手工标注或旧版 CLI） | 不会 | `not_recorded` |
| 起点 commit 不在本检出中 | 不会 | `not_in_checkout`（需为该项目另建套件） |
| 已被默认分支或提案覆盖 | 不会 | 列于 `covered` |
| Benchmark trial 的失败 | 从不列出 | Benchmark 度量工具而非团队日常工作 |

---

## 关联知识节点

- 核心概念：[Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 量化与基准：[Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [Scorers 指南精编译](teamai-guide-scorers-digest.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)

[^teamai-self-improvement]: TeamAI Self-Improvement Guide (`raw/teamai-guide-self-improvement.md`).
