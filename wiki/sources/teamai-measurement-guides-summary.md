---
title: "Benchmark、Dashboard、用量上报与评分器指南摘要（总览导览）"
type: source-summary
description: "TeamAI CLI v0.22.0 四篇核心量化指南（benchmarks、dashboard、reporting、scorers，共 3,018 行 / ~240 KB）的总览路由与逐篇精编译导览入口。"
created: "2026-12-16"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/measurement
  - architecture/self-improvement
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "b283de362cbb7cdf27f74a8622af3da75f77adee04c720fa58c275e0cda7025a"
sources:
  - id: teamai-benchmarks
    resource: "/raw/teamai-guide-benchmarks.md"
    title: "TeamAI Benchmarks Guide (zh-CN)"
  - id: teamai-dashboard
    resource: "/raw/teamai-guide-dashboard.md"
    title: "TeamAI Dashboard Guide (zh-CN)"
  - id: teamai-reporting
    resource: "/raw/teamai-guide-reporting.md"
    title: "TeamAI Reporting Guide (zh-CN)"
  - id: teamai-scorers
    resource: "/raw/teamai-guide-scorers.md"
    title: "TeamAI Scorers Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T03:15:00Z" }
aliases:
  - "TeamAI Measurement Guides"
x-kc-corroborates:
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
x-kc-extends:
  - "/wiki/sources/teamai-workflows-and-scorers-defaults.md"
x-kc-complements:
  - "/wiki/sources/teamai-guide-benchmarks-digest.md"
  - "/wiki/sources/teamai-guide-dashboard-digest.md"
  - "/wiki/sources/teamai-guide-reporting-digest.md"
  - "/wiki/sources/teamai-guide-scorers-digest.md"
---

# 📥 Benchmark、Dashboard、用量上报与评分器指南摘要（总览导览）

## TL;DR
- **受控因果基准（`benchmarks.md`）**：支持 `team: [pulled, none]` 无团队资源基线对比、`team: { without: [<path>] }` + `covers:` 单资源消融（输出 `fit`/`missed`/`extra`/`idle`/`unknown` 与 95% Newcombe 区间）、`role:` / `recall: true` 对照臂，以及 `teamai-sessions-to-tasks` 按改动规模（S/M/L/XL）从历史会话批量生成测试任务。[^teamai-benchmarks]
- **多维可视化看板（`dashboard.md`）**：`teamai dashboard`（默认 `http://localhost:3721`）按执行、上下文、改进三组展示趋势；改进中心对比 7/30/90 天用量与影子技能，Benchmarks 页标记 `团队资源已改动` / `工具已更新` 拐点并支持与生产评分率并排对照，Tokens & Cost 页暴露 `/api/tokens` 与 `/api/tokens/team` 接口。[^teamai-dashboard]
- **遥测周报与会话产出（`reporting.md`）**：`teamai pull` 默认向 `teamai-reports` 上报技能用量、干预次数与会话产出；`teamai digest` 按 `attended`/`unattended`/`not recorded` 拆分输出 7 天环比、人类干预率（`interrupt`/`toolReject`/`correction`）与空闲 `idle`（默认 6h）后归类的会话成果（`commit`/`pr`/`learning`/`none`）。[^teamai-reporting]
- **评分器与隔离审计（`scorers.md`）**：支持目录化 Rubric（`scorers/<name>/SCORER.md` + `${TEAMAI_SCORER_DIR}`）、`sessions: true` 会话自动评判、人类终端专享手动标注（`invoke: deny`，写入 `judge: { kind: "human" }`），以及 `verified`（Claude Code / codex-cli / 独立目录 OpenCode）与 `best-effort` 工具隔离分层。[^teamai-scorers]

## 核心条款与要点

### 四篇逐篇精编译导览表（无损细节请直达分篇精编译）

| 原始指南（行 / 体积） | 逐篇精编译入口 | 覆盖核心明细与契约 |
| :--- | :--- | :--- |
| `raw/teamai-guide-benchmarks.md`（1,336 行 / ~93.5 KB） | [Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) | `SUITE.yaml` 16 键与任务 8 键、`check.add`/`protect` 禁忌、`benchmark run/try` 退出码、`teamai-correctness.md`、`strict: true` 8 扣留变量、成本估算、3 条回归配对规则、CI 模板与自建驱动协议 |
| `raw/teamai-guide-scorers.md`（995 行 / ~77.6 KB） | [Scorers 指南精编译](teamai-guide-scorers-digest.md) | `deliver: pr` 三阶段预判、`scoring.yaml` 收敛与 `batch` 死锁/`samplingRate` 陷阱、三大默认评分器、`teamai-finished-sessions` 4 时钟、`--drain` 6 步、`score_override_*` 9 拒收码与 8 工具隔离 |
| `raw/teamai-guide-dashboard.md`（558 行 / ~61.5 KB） | [Dashboard 指南精编译](teamai-guide-dashboard-digest.md) | 侧栏 3 组 IA 与 6 项隐私红线、3 个 JSON API、`requests.jsonl` 13 字段 Schema、`modelAliases` 回溯计价、资源分层 8 状态、13+ 平台 Session 同步迁移、8 类脱敏规则与 10 秒串行锁回滚 |
| `raw/teamai-guide-reporting.md`（129 行 / ~7.2 KB） | [Reporting 指南精编译](teamai-guide-reporting-digest.md) | 三层上报开关与 `auto-report: pending`、`teamai digest` 周报全貌、`stats/<member>.yaml` 模式拆分、`outcomes` 4 类判定与 `reported-outcomes.json` 去重、4 种技能调用识别文法 |

### 1. Benchmark 套件与受控对比（`benchmarks.md`）
- **无团队基线与资源消融**：
  - `team: none` 模拟完全不带团队资源的裸工具基线；若本机 User Scope 已向该工具交付资源，`start` 会直接拒绝以防基线污染。[^teamai-benchmarks]
  - `team: { without: [<path>, ...] }` 搭配任务字段 `covers:` 生成单资源效果表：精确统计 `fit`、`missed`、`extra`、`idle` 与 `unknown`（工具不报告 skill 加载），并给出"覆盖它的任务 vs. 其他任务"通过率差值与 95% 区间。[^teamai-benchmarks]
- **角色、Recall 与交叉矩阵**：
  - `role:` 让对照 arm 使用 `manifest/roles.yaml` 中指定角色的知识与技能（不能与 `team: none` 共用）；`recall: true` 在沙箱中开启 Recall 并记录 `recallProvenance` 索引版本；`matrix` 支持在 `tool`、`model`、`team`、`workflow`、`role` 间生成 2–12 个对照 arm。[^teamai-benchmarks]
- **任务基线校验与历史会话转任务**：
  - `teamai benchmark try` 校验任务在 `startingCommit` 失败、在 `solutionCommit`（恢复 `protect` 路径并写入 `check.add` 后）通过；带 `check` 的任务在运行前自动验证起始基线失败，若起始即通过则标记 `invalid: check passes without changes` 跳过 trial。[^teamai-benchmarks]
  - `teamai-session-to-task` 与 `teamai-sessions-to-tasks` 从本地及队友推送的历史会话提取带干净 `start`/`solution` 提交的任务，默认按改动行数与文件数分桶（`S=40,3 M=200,10 L=800,30`，超出为 `XL`）。[^teamai-benchmarks]
- **统计判定、成本与评判校准**：
  - 输出 `Cost per passed trial` 与 Pareto `dominates` / `dominated` 标记；当配对通过率差值的 95% 区间（Newcombe）跨过零时明确标记 `not separated`（`--fail-on-regression` 仅在下降超出偶然范围时失败）。[^teamai-benchmarks]
  - `calibration: { rate: <0..100> }` 抽取 `check` 失败的 trial 交给正确性评判模型打标，量化 `False pass rate`（假阳性放行率）以验证廉价评判模型是否可信；运行记录发布至 `teamai-reports` 分支 `benchmarks/runs/<run>.json`。[^teamai-benchmarks]

### 2. Dashboard 可视化看板（`dashboard.md`）
- **改进中心（7 / 30 / 90 天窗口）**：汇总 `teamai-reports` 中的成员推送统计，展示结束会话数、成功率、纠偏率、已知费用、对话轮数、缓存读取占比（对比上一等长周期），并列出团队技能采纳排行、仍在使用的已移除"影子技能"、摩擦信号比例与知识维护建议。[^teamai-dashboard]
- **Benchmarks 多页签分析**：
  - **Arm / 对比 / 团队变更** 三页签分别支持多模型性价比（通过率与成本 Pareto 虚线）、配对 Arm 95% 区间对比（自动排除更换评判器的配对）、按团队 Commit 追踪增益与工具版本升级拐点线（`团队资源已改动`、`工具已更新`）。[^teamai-dashboard]
  - 带角色的 arm 会自动关联生产中同角色评分器的通过率与 95% Wilson 区间，直接对比离线基准与线上生产表现。[^teamai-dashboard]
- **Token 与费用、人工干预及运行指纹**：
  - 按 [LiteLLM 价格表](https://github.com/BerriAI/litellm/blob/main/model_prices_and_context_window.json) 计价（支持 `modelAliases` 映射公司网关别名）；数据留存 `~/.teamai/dashboard/requests.jsonl`（90 天，不含提示词）；团队视图在窗口内排除未上报或关闭上报的成员，**绝不按 0 计入**，并提供 `/api/tokens` 与 `/api/tokens/team` JSON API。[^teamai-dashboard]
  - 人工干预统计 `interrupt`、`toolReject` 与 `correction`（支持团队自定义 `correctionKeywords`）；`meta.json` 留存 `team.revision`、`selection.primaryRole` 与 `project.commit`。[^teamai-dashboard]

### 3. 使用统计上报与周报（`reporting.md`）
- **上报开关与本地兜底**：`teamai pull` 默认附带提交至 `teamai-reports`（团队仓 `usageReport: false` 或成员 `usageReportEnabled: false` 可关闭）；未确认成功时数据保留本地并在 `teamai status` 提示 `auto-report: pending`。[^teamai-reporting]
- **周报核心维度（`teamai digest`）**：
  - 7 天环比趋势：`Session success`、`Avg prompts/session`、`Avg active duration`、`Avg LLM request cost (est.)`、`Cache read share`、`Correction rate`。[^teamai-reporting]
  - 按 `attended` / `unattended` / `not recorded` 拆分提示词、干预、Token 与每日统计，严格排除 `teamai` 自身启动的工作流/评审子会话。[^teamai-reporting]
- **会话产出（Session Outcomes）与技能计数规则**：
  - 会话空闲达到 `teamai-finished-sessions` `idle`（默认 6 小时）或无人值守执行 `teamai score --drain` 后，按运行模式归类 `commit`、`pr`、`learning`、`none` 产出及其每会话 Token 与干预次数（同一会话可同时计入 `pr` 与 `learning`，各行不直接相加）。[^teamai-reporting]
  - 技能调用在每轮对话中每个已安装技能最多计一次，过滤普通路径与 URL 片段。[^teamai-reporting]

### 4. 评分器、目录化 Rubric 与隔离级别（`scorers.md`）
- **文件/目录格式与角色命名空间**：
  - 支持单文件 `scorers/<name>.md` 与目录 `scorers/<name>/SCORER.md`（通过 `${TEAMAI_SCORER_DIR}` 引用旁边的 `rubric.md` / `examples/`，目录限 UTF-8 文本、无符号链接、总计不超过 1 MB）。[^teamai-scorers]
  - `scorers/<namespace>/` 需在 `manifest/roles.yaml` 声明 `resources.scorers: [<ns>]` 才下发；未被任何角色/项目引用的子目录视为共享。[^teamai-scorers]
- **会话自动评分、手动标注与默认评分器度量**：
  - `scorers/scoring.yaml` 配置 `sessions: { attended, unattended }`（`off`/`ask`/`auto`）、`skill_routing`、`recall_adoption` 与 `daily_limit`（默认 10）；开启 `skill_routing: true` 后可由 `fit` / `idle` / `extra` / `missed` 计算技能精确率与召回率。[^teamai-scorers]
  - 成员在个人终端运行 `teamai score --session <id> --scorer <name> --label <val> --push` 打人工基线标签（Agent 会话中调用会触发 `invoke_denied`），以 `judge: { kind: "human" }` 与模型标签并存，供 `digest` 与 Dashboard 计算 Judge-Human 一致率。[^teamai-scorers]
- **评审工具隔离水位与标签存储**：
  - `isolation: verified`（严格只读、禁网络禁写禁 MCP）支持 **Claude Code 2.1.308**、**codex-cli 0.163.0** 与非仓库目录运行的 **OpenCode v2.1.2**；CodeBuddy、WorkBuddy、Cursor CLI、Pi 与 Antigravity CLI 为 `best-effort`，不能评判要求 `verified` 的评分器。[^teamai-scorers]
  - 标签发布至 `teamai-reports` `scores/<member>/<YYYY-MM>.jsonl`，评审理由 `<dataHome>/scores/reasoning/` 永不发布。[^teamai-scorers]

## 关联知识节点

- 逐篇精编译：[Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [Scorers 指南精编译](teamai-guide-scorers-digest.md) · [Dashboard 指南精编译](teamai-guide-dashboard-digest.md) · [Reporting 指南精编译](teamai-guide-reporting-digest.md)
- 核心概念：[Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md)
- 源摘要：[默认工作流与默认评分器契约摘要](teamai-workflows-and-scorers-defaults.md) · [Git 原生记忆与团队智能平台历史设计稿摘要](teamai-memory-and-intelligence-designs.md)
- 实体与综合：[TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)

[^teamai-benchmarks]: TeamAI Benchmarks Guide (`raw/teamai-guide-benchmarks.md`).
[^teamai-dashboard]: TeamAI Dashboard Guide (`raw/teamai-guide-dashboard.md`).
[^teamai-reporting]: TeamAI Reporting Guide (`raw/teamai-guide-reporting.md`).
[^teamai-scorers]: TeamAI Scorers Guide (`raw/teamai-guide-scorers.md`).
