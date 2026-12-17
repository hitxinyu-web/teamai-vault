---
title: "Reporting 指南精编译（使用统计上报、周报、运行模式与会话产出契约）"
type: source-summary
description: "raw/teamai-guide-reporting.md（129 行）逐行精编译：上报三层开关与 pending 兜底、teamai digest 7 天环比周报、运行模式拆分规则、Session Outcomes 4 类产出判定与去重，以及多工具技能调用识别文法。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/measurement
  - architecture/telemetry
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "7014de64444795071aa5fe1c1c3e978222d2bb093a5e501b5428f53825ba9544"
sources:
  - id: teamai-reporting
    resource: "/raw/teamai-guide-reporting.md"
    title: "TeamAI Reporting Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T03:15:00Z" }
aliases:
  - "TeamAI Reporting Guide Digest"
  - "Session Outcomes Schema"
x-kc-extends:
  - "/wiki/sources/teamai-measurement-guides-summary.md"
x-kc-corroborates:
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
---

# 📥 Reporting 指南精编译（使用统计上报、周报、运行模式与会话产出契约）

## TL;DR
- **三层上报开关与本地兜底**：`teamai pull` 默认向 `teamai-reports` 提交会话与次数（工作流同时提交运行记录），可分别在团队 `teamai.yaml`（`usageReport: false`）、全局 `~/.teamai/config.yaml` 或单工作区 `config.yaml`（`usageReportEnabled: false`）关闭，并由 `teamai doctor` 诊断开关生效来源；未确认送达时 `teamai status` 显示 `auto-report: pending since <time>` 并保留首次失败时间。[^teamai-reporting]
- **严格排除自启会话的模式拆分**：`stats/<member>.yaml` 仅统计成员自身会话，**完全排除 teamai 自启的工作流步骤/评审会话**（被步骤接管的会话仅计到步骤前），而工具为 skill 驱动启动的子代理/worktree 仍计入成员；`prompts`/`interventions`/`tokens`/`daily` 按 `attended`/`unattended`/`not recorded` 拆分，增量轮次按会话**最新一条事件的模式**归类。[^teamai-reporting]
- **Session Outcomes 4 类产出与防重机制**：空闲达 `idle`（默认 6h）或无人值守 `teamai score --drain` 时按 `commit`、`pr`、`learning`、`none` 归类，并通过 `reported-outcomes.json` 保证每会话仅计一次；同时具有 PR 和 learning 的会话**同时计入两行**故各行不可相加，且远端仅发布计数，会话 ID/commit/PR URL 仅留本机。[^teamai-reporting]
- **多工具技能调用识别文法**：覆盖工具调用、读取 `SKILL.md` 与 4 类提示词显式语法（`/skill`、Codex `$skill`、Pi `/skill:name`、CodeBuddy `@command://name`），仅统计已安装技能、每提示每技能最多 1 次，并自动过滤磁盘路径与 URL 路径段。[^teamai-reporting]

---

## 核心条款与要点

### 1. 上报三层开关、诊断与失败兜底

| 层级 | 配置位置与字段 | 行为与兜底规则 |
| :--- | :--- | :--- |
| **团队级** | `teamai.yaml` → `usageReport: false` | 全团队默认关闭自动使用统计上报 |
| **本机全局级** | `~/.teamai/config.yaml` → `usageReportEnabled: false` | 本机覆盖关闭 |
| **单工作区级** | 工作区 `config.yaml` → `usageReportEnabled: false` | 单工作区覆盖关闭 |
| **诊断与待重试** | `teamai doctor` / `teamai status` / `teamai pull --verbose` | `doctor` 显示当前开关及其配置来源；自动上报未确认时数据留存本地，`status` 提示 `auto-report: pending since <time>`（连续失败保留首次时间）；上报成功或关闭上报后再次 `pull` 清除提示，且关闭上报**保留本地已记录数据** |

---

### 2. `teamai digest` 周报全貌

无上报数据时返回 `No team usage data available yet.`；有数据时输出 7 大区块：[^teamai-reporting]

1. **7 天环比趋势**（`7d vs prior 7d`）：`Session success`（% + ended 数）、`Avg prompts/session`、`Avg active duration`、`Avg LLM request cost (est.)`、`Cache read share`、`Correction rate`。
2. **Most Used Skills**：调用次数 Top 排行 + 星级 + `Total skill invocations` + `Unique skills used`。
3. **Session Highlights** & **New Learnings This Week**：本周高亮与新增经验清单。
4. **Session Autonomy (Human Intervention)**：团队均值、细分计数（`interrupt` / `reject` / `correction`）及按 `attended` / `unattended` / `not recorded` 会话数。
5. **Session Outcomes (finished sessions)**：按 `(runMode, outcome)` 汇总 `sessions`、`tokens/session`、`interventions/session`（明确注明同会话兼有 PR 与 learning 时计入两行，各行不直接相加）。
6. **Lifetime Conversation & Token Usage**：累计人类提示词及 `input` / `output` / `cache read` / `cache write` Token 分解（均按运行模式拆分）。

---

### 3. 会话统计边界与 `stats/<member>.yaml` 运行模式拆分

- **统计范围边界**：
  - `teamai` 自己启动的会话（工作流步骤、评审步骤）**不计入任何一项**。
  - 用户会话被工作流步骤继续后，只统计该步骤之前的部分。
  - 编程工具为 skill 驱动运行启动的会话（如子代理或 worktree 任务）**仍算作用户会话**。[^teamai-reporting]
- **模式归类规则**：
  - `stats/<member>.yaml` 将 `prompts`、`interventions`、`tokens` 与 `daily` 拆入 `attended` 与 `unattended`（如 CI Hook）。
  - 差值部分（升级前旧计数或升级后无新增事件的会话）无模式标记，在 `digest` 与仪表盘显示为 `not recorded`。
  - 同一会话自上次上报以来新增的轮次，统一按该会话**最新一条事件的模式**计入。[^teamai-reporting]

---

### 4. Session Outcomes（会话产出）判定、去重与隐私红线

- **触发时机**：会话空闲达到 `teamai-finished-sessions` 的 `idle`（团队未改时为 **6 小时**）后在下次上报记入 `outcomes`；无人值守会话由结束任务的 `teamai score --drain` 触发上报（保证临时 Runner 也能记账）。[^teamai-reporting]
- **4 类产出精确口径**：

| `outcome` | 判定依据与关键边界 |
| :--- | :--- |
| `commit` | 在会话所在检出中、从会话开始到最后一次 Stop 之间，**以本人 git 身份**提交的 commit |
| `pr` | 会话 Stop 时所在最后分支（分离 HEAD 沿用之前分支）上包含上述 commit 且查询时处于打开状态的 PR/MR；每次上报持续轮询直至找到，故**会话结束前已合并的 PR 仍计入**；使用 `deliver: pr` 凭据，查询失败不计入 |
| `learning` | `teamai contribute` 为该会话记录的经验（优先 `--session-id`，否则为智能体当前会话） |
| `none` | 以上产出均无 |

- **去重、升级兼容与隐私边界**：
  - 同目录 `reported-outcomes.json` 标记已计入会话，确保**每个会话只计一次**；同时产出 PR 与 learning 会出现在两行（各行不可相加）。
  - 升级到支持会话产出的版本后，**首次上报跳过历史已结束会话**（因旧版本未保存 commit 与 learning 关联）。
  - **隐私红线**：远端上报**只发布计数**；会话 ID、commit 哈希、PR URL 与 learning ID 仅保存在本机仪表盘事件中。[^teamai-reporting]

---

### 5. 多工具技能调用识别规则

以下情形均计为一次技能使用（**仅统计该工具已安装的技能，每个技能在单次提示中最多记 1 次**）：[^teamai-reporting]
1. Agent 主动调用技能工具，或读取某技能的 `SKILL.md`。
2. 用户提示词显式点名技能（支持 4 种工具文法）：
   - 提示词开头的 `/<skill>`（通用斜杠命令）
   - Codex 中的 `$<skill>`
   - Pi 中的 `/skill:<skill>`
   - CodeBuddy 中的 `@command://<skill>`
3. **防误判过滤**：类似 `/Volumes/External/project` 的磁盘路径与 URL 路径段不计入技能调用；历史已记录使用数据不溯及改写。[^teamai-reporting]

---

## 关联知识节点

- 导览总纲：[Benchmark、Dashboard、用量上报与评分器指南摘要](teamai-measurement-guides-summary.md)
- 姊妹精编译：[Dashboard 指南精编译](teamai-guide-dashboard-digest.md) · [Scorers 指南精编译](teamai-guide-scorers-digest.md)
- 综合与治理：[TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md)

[^teamai-reporting]: TeamAI Reporting Guide (`raw/teamai-guide-reporting.md`).
