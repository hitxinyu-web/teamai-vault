---
title: "Benchmarks 指南精编译（SUITE/Task Schema、统计回归与 CI 契约）"
type: source-summary
description: "raw/teamai-guide-benchmarks.md（1,336 行）逐行精编译：SUITE/Task 全量 Schema 与校验规则、CLI 与退出码、teamai-benchmark.yaml 与 teamai-correctness.md、成本估算、统计回归配对及自建驱动协议。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/measurement
  - architecture/benchmarks
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "b283de362cbb7cdf27f74a8622af3da75f77adee04c720fa58c275e0cda7025a"
sources:
  - id: teamai-benchmarks
    resource: "/raw/teamai-guide-benchmarks.md"
    title: "TeamAI Benchmarks Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T03:15:00Z" }
aliases:
  - "TeamAI Benchmarks Guide Digest"
  - "SUITE.yaml Schema"
x-kc-extends:
  - "/wiki/sources/teamai-measurement-guides-summary.md"
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
x-kc-corroborates:
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
---

# 📥 Benchmarks 指南精编译（SUITE/Task Schema、统计回归与 CI 契约）

## TL;DR
- **完整套件与任务契约**：套件目录 `benchmarks/<suite>/`（或命名空间 `benchmarks/<ns>/<suite>/`）接受互斥的 `SUITE.yaml` / `suite.yaml`，含 16 个套件键与 8 个任务键；`check.add` 支持从 `solutionCommit` 写入（字符串）或从套件目录写入（`{ from, to }`，改变 `sourceHash`），且 `setup` 运行在写入 `check.add` 之后，因此 `git clean -fdx` 会误删刚写入的测试文件。[^teamai-benchmarks]
- **第三内置默认评分器与工作流边界**：`scorers/teamai-correctness.md`（变量 `task.prompt`、`task.successCriteria`）是继 `teamai-routing`、`teamai-adoption` 之后的第 3 个内置默认评分器；`workflows/teamai-benchmark.yaml` 由 6 主步骤 + 4 `finally` 步骤（`report`/`checks`/`results`/`regression`）构成，其中 `trials` 步骤强制 `requires: { isolation: sandbox, strict: true }` 并精确扣留 8 个凭据变量。[^teamai-benchmarks]
- **精确统计口径与回归 3 优先级规则**：单 arm 与校准采用 **95% Wilson 区间**，两 arm 配对通过率差值跨零标 `not separated`；`Cost per passed trial` 配对 `dominates`/`dominated` 仅看点估计、不证明相当；`--fail-on-regression` 依据 3 条优先配对规则输出 `dropped`（exit 1）/ `held` / `no_comparable` / `off` 四态。[^teamai-benchmarks]
- **CLI 命令边界与本地安全警示**：仅存在 `benchmark run` / `try` / `plan` / `report`（不存在 `list`/`compare`/`publish`）；`benchmark run` 即使全 trial 失败只要 check 正常仍退出 `0`；本地驱动当前运行 `claude`、`codex`、`opencode`，且本机运行时保留主目录并使 agent 可搜到本机 `benchmarks/` 与 check 文件（存在泄题风险）。[^teamai-benchmarks]

---

## 核心条款与要点

### 1. `SUITE.yaml` / `suite.yaml` 完整 Schema 与校验规则

目录位置：`benchmarks/<suite>/SUITE.yaml` 或 `suite.yaml`（**同目录不可同时存在**），任务放在 `tasks/*.yaml`；放在 `benchmarks/<namespace>/<suite>/` 下时按 `manifest/roles.yaml` / `manifest/projects.yaml` 分发。[^teamai-benchmarks]

| 套件字段 | 精确规格、范围与默认值 | 关键校验 / 拒收 / 陷阱 |
| :--- | :--- | :--- |
| `schemaVersion` | `v1alpha1` | 唯一支持版本；不同 `schemaVersion` 历史记录不合并、不参比回归 |
| `name` / `description` | 字符串 | 套件名与说明 |
| `repo` | 目标代码仓 URL | **必须是不带凭据**的 `https`、`ssh` 或 `git` URL |
| `defaults` | 5 个合法键：必填 `tool`，可选 `model`、`team`、`workflow`、`role` | 明确区别于工作流 `defaults` |
| `arms` | **1 到 6 个**；与 `matrix` 互斥 | 每个 arm **最多修改一个 `defaults` 键**，最多允许一个不改任何键 |
| `matrix` | 代替 `arms`；可交叉 `tool`、`model`、`team`、`workflow`、`role`（**不含 `recall`**） | 至少一键含 `>= 2` 值；生成 **2–12 个** arm；命名按变化键值拼接（非 `[A-Za-z0-9_-]` 转 `-`，如 `without: [skills/auth-tokens]` → `without-skills-auth-tokens`） |
| `team` | `pulled`（默认）/ `none` / 分支·tag·commit（写团队仓原名如 `next`，禁止 `origin/next`）/ `{ without: [<path>, ...] }` | `team: none` 若本机 User Scope 向该工具交付资源则启动拒绝；**self 模式下所有 arm 报 `team_ref_blocked`**；`team.without` 4 类拒收：① 路径不在 pulled 修订或为 `teamai.yaml`；② 嵌套在另一路径内；③ 去掉后对当前成员交付结果零变化；④ 共享路径被已接收命名空间同名副本覆盖（须同时列出命名空间路径）。删除共享文件单条目（单个 MCP/hook/env/alias）须建团队仓分支 |
| `workflow` | 在每个任务上以 `task` 为输入运行团队工作流 | 拒收码 `arm_workflow_unrunnable`（缺 `task` 输入、有其他必填输入、含 `finally`、步骤含 `deliver`/人工询问/打开 `continue` 外工作区/`workspace: continue` 跑 `for_each`/`workflow: { from }`、或 prompt 跑 `agent` 但未在 `defaults` 设 `model`）；多命名空间冲突报 `workflow_namespace_conflict`；时长与预算按所有 prompt 累加，`max_turns` 记入 `unenforced` |
| `role` | 取自 `manifest/roles.yaml`；与 `team: none` 互斥 | 缺省报 `role_unavailable`；未指定 `role` 的 arm 在含角色套件显示 `member's roles`；`matrix` 交叉角色仅配对单维差异对 |
| `recall` | 布尔值，默认 `off` | **`recall: true` 不算更改 `defaults` 键，不能进 `matrix`**；开启后加载资源带 `Related:` 行，记录 `recallProvenance`（试验实际查询及读到的搜索索引版本；未提交/构建变更检出可缺；`learnings` 为 `null` 表无 learnings；单 trial 可报多版本） |
| `model` | `models/aliases.yaml` 别名或直接模型名 | 别名在启动时按 arm 工具解析（同一别名在不同机器解析为不同模型**不算 `Deviations`**） |
| `repetitions` | `1` 到 `10`，**默认 `3`** | 每任务每 arm 重复次数 |
| `parallel` | `1` 到 `32`，**默认 `1`** | 同时受本机 `workflows.max_parallel`（默认 `1`）封顶，**两者须同时设置**；并发竞争 CPU/网络/限流，仅比较相同 `parallel` 运行 |
| `timeout` | **必填**，整轮运行超时（如 `45m`） | 必须小于 CI 任务超时，否则表格打印前被杀 |
| `trial` | 可选 `{ timeout, budget: { tokens }, max_turns }` | `trial.timeout` 须短于套件 `timeout`；`max_turns` 仅传 Claude（其他记 `unenforced: ['max_turns']`）；Codex 结束才报 token、CodeBuddy 不实时计数均记 `unenforced: ['budget']`；不报 token 工具以 `error` 结束；不能结束一轮驱动记 `unenforced: ['on_limit']`；触限停止本轮后继续 check/评判（计任务失败，`Stopped by a limit`），`unenforced` 计入 `Deviations` |
| `setup` | 可选命令（如 `{ command: npm ci }`） | 先于工具/check 在全新克隆运行；**基线中在写入 `check.add` 之后执行**（`git clean -fdx` 会删掉刚写入的 `check.add`） |
| `scorers` | 套件级评分器名称列表 | 缺失时 `review --branch` 失败、`pull` 警告、start 拒绝 |
| `calibration` | `{ rate: 0..100 }`，**默认 `0`** | 仅对同时有 `check` 与 `successCriteria` 且 `check` 失败的 trial 生效 |

---

### 2. 任务 YAML（`tasks/*.yaml`）与基线校验规则

- **8 个任务字段**：`schemaVersion: v1alpha1`、`title`、`prompt`、`startingCommit`（40 位完整 SHA）、`solutionCommit`（可选 40 位 SHA）、`check`（`{ run, protect, add }`）、`successCriteria`、`covers`、`source`、`scorers`。既无 `check` 又无 `successCriteria` 会在 `pull`/`review` 报精确文件名与行号错误。[^teamai-benchmarks]
- **`check.protect` 3 类不可保护路径**：check 运行前将 `protect` 恢复为 `startingCommit` 字节并删除 agent 新增文件。禁止保护：① `setup` 写入的构建目录；② Git LFS 或 `eol=crlf` 检出转换文件（字节不一致直接 `error`）；③ 子模块内路径（直接 `error`）。[^teamai-benchmarks]
- **`check.add` 两种形态与 7 条拒收**：
  1. **字符串路径**：从 `solutionCommit` 写入；拒绝含通配符、缺 `solutionCommit`、未被 `protect` 匹配。
  2. **`{ from, to }` 对象**：从套件目录文件或目录写入（无需 `solutionCommit`；目录默认跳过点文件如 `.DS_Store`，点文件须在 `from` 显式指明；按字节写入并保留可执行位；修改会改变任务 `sourceHash`）；拒绝套件外路径、符号链接、`to` 含 `..` 或通配符、未被 `protect` 匹配、两条目写同一路径。[^teamai-benchmarks]
- **双判流与任务级 `covers` / `scorers`**：
  - `check` + `successCriteria` 联用时：`check` 失败直接打失败标签（`decidedBy: check`）并跳过评判；`check` 通过则交评判器按 agent 留下的 diff（不含恢复的 `protect` 和 `check.add`）判定（`decidedBy: judge`）。
  - `covers` 在 `plan` 阶段拒收：① 没有任何 arm 收到的路径；② 两个同名的 skill 路径（trial 加载记录只有裸名）。
  - 任务级 `scorers` 与套件级合并去重，**拒绝含 `:` 的名称**（如 `teamai:correctness:<task>`），修改会改变任务 `sourceHash` 阻断回归配对。[^teamai-benchmarks]

---

### 3. CLI 全量命令、退出码与会话转任务

| 命令 / 工作流 | 核心标志与精确行为 / 退出码 |
| :--- | :--- |
| `teamai benchmark run <suite>` | `--sandbox`（兼作后续 `workflow resume` 凭证）、`--driver <name>`（回退 `workflows.driver` → `local`）、`--member-aliases`（`~/.teamai/models/aliases.yaml` 优先于团队别名，来源标 `member`）、`--task <id>`（可重复，部分运行不顶替当前版本）、`--arm <name>`（可重复）、`--fail-on-regression`。**退出码**：`0` = 运行完写出报告且无 `finally` 关卡失败（**所有 trial 失败但 check 正常仍退出 0**，`record: pending` 不改退出码）；`1` = 启动被拒、超时/取消、或 `report`/`checks`/`results`/`regression` 任一关卡失败 |
| `teamai benchmark try <task.yaml>` | 在 `repo` 检出目录运行，上溯两级读 `SUITE.yaml`，**无需 `teamai init`**，自动 fetch 缺失 SHA，不写记录。**10 种场景退出码**：通过/无 `solutionCommit`/纯 `successCriteria` → `0`；起始即通过、解决方案失败、恢复 `protect` 后失败、`check.add` 缺文件、工具不可运行、`setup` 失败 → `1`（本地执行代码前注意安全） |
| `teamai benchmark plan` / `report` | 内部工作流命令：`plan` 冻结 pulled 修订与 fetch 提交；`report` 读 `COMPARE=true/false` 输出 `{ text, table, regression, unchecked, unmeasured }` 并发布至 `teamai-reports`（**不存在 `benchmark list`/`compare`/`publish` 子命令**） |
| `teamai-session-to-task` | `--describe` 自动提议 `session`/`source`/`start`/`solution`/`suite`；支持 3 种审批模式；同一 `draft id` 复用到幂等分支 `teamai/session-to-task/<suite>/<id>` 更新同 PR；`../escape` 在审批前拒收 |
| `teamai-sessions-to-tasks` | 4 步（`local` → `pushed` → `pick` → `draft`，`for_each` `max_parallel: 1`），默认 `sizes: "S=40,3 M=200,10 L=800,30"`、`--within 30d`；底层调用 `session list --finished --all --within 30d --suite ... --sizes ... --json` 与 `session show`/`pull`。**8 种 `leftOut` 字面量**：`no recorded end`、`no recorded start`、`started with tracked files modified`、`ended with tracked files modified`、`ended on the commit it started at`、`a task of the suite already comes from it`、`commits not in the suite repo`、`archived without recorded commits`（从会话贡献过 learning **不会**被排除） |
| 隔离与计划恢复限制 | `workflow resume <run>` 版本不兼容报 `benchmark_plan_outdated`（剩含 `finally` 停跑但可 `cancel`）；`plan` 前 `workflow cancel <run> <step>` 报 `step_not_found`；隔离运行导致 `workflow publish`/`--claim` 报 `isolated_run`、`workflow retry` 拒绝并提示重跑 `benchmark run` |

---

### 4. `teamai-benchmark.yaml` 工作流、`teamai-correctness.md` 与安全隔离

- **`workflows/teamai-benchmark.yaml` 结构与覆写契约**：
  - 6 主步骤（`plan` → `trials` [`workflow: { from: plan }`, `requires: { isolation: sandbox, strict: true }`] → `subjects` → `score` [`for_each`, `teamai-score`, `batch: true`, `demand: named`, `timeout: 2h`, `continue_on_failure: true`] → `calibration-subjects` → `calibrate` [`store: false`, `batch: false`, `demand: named`, `timeout: 2h`]）+ 4 `finally` 步骤（`report` → `checks` → `results` → `regression`）。
  - 团队覆写须保留 `suite`（及对应标志所需的 `aliases`/`tasks`/`arms`/`fail_on_regression`）输入、`plan` id 与 `finally.report`；多命名空间冲突报 `workflow_namespace_conflict` 且**绝不回退内置版本**；移除 `strict: true` 后不再扣留凭据且退回工具自身权限。[^teamai-benchmarks]
- **安全隔离与本地泄题边界**：
  - `strict: true` 在 `trials` 步骤**精确扣留 8 个环境变量**：`GITHUB_TOKEN`、`GH_TOKEN`、`GITLAB_TOKEN`、`GL_TOKEN`、`CI_JOB_TOKEN`、`SSH_AUTH_SOCK`、`GIT_ASKPASS`、`SSH_ASKPASS`；起始提交克隆无 remote。[^teamai-benchmarks]
  - **本地驱动诚实暴露面**：本地当前支持 `claude`、`codex`、`opencode`（未找到工具的 arm 标 `not_run`）；但**本机主目录保持原样**（不剥离登录态/MCP/插件），且本机团队检出及 trial 旁安装副本含 `benchmarks/` 与 check 文件，能搜索本机的 agent **可能找到它们导致泄题**。[^teamai-benchmarks]
- **第 3 个内置默认评分器 `scorers/teamai-correctness.md`**：
  - 内置模板默认 `labels: [correct(1), incorrect(0)]`、`passingScore: 1`、`samplingRate: 100`，使用变量 `{{ task.prompt }}` 与 `{{ task.successCriteria }}`（纯 check 任务为空字符串），提示词明确指示：*“Do not read the transcript. Decide only on the success criteria.”*。团队覆写允许自定义多级标签（如 `partial: 0.5`），超过 2 个标签时 Arm 表自动新增 `Mean correctness score` 列。[^teamai-benchmarks]

---

### 5. 统计口径、成本估算、评判固定与回归配对

1. **启动前成本估算**：基于本机或 `teamai-reports` 最近一次成功同套件运行，arm 成本 = `trial 数 × 历史单 trial 成本中位数`（范围取四分位数），评判成本按批处理/混合任务最大次数计；缺历史打印 `No earlier run of <suite> to estimate from.`，缺成本标 `unknown` 且总计标 `incomplete`，永不阻断运行。[^teamai-benchmarks]
2. **8 张结果表与 `dominates`/`Deviations`/`verdicts`**：
   - 结果输出包含 `Arm`、`用量`、`任务`、`评分器`、`评判校准`、`基线`、`Skill`（`unknown` 表工具不报加载）、`资源效果`（仅单路径 `without` 生成；skill 外资源读作 `not observed`；`unknown` 不计入加载/未加载通过率）8 张表。
   - **统计学精确用语**：单 arm / 评分器 / 校准用 **95% Wilson 区间**；两 arm 通过率差值在 CLI 中仅称“配对差值的 95% 区间”（`not separated` 表跨零），`dominates`/`dominated` 对比默认 arm（不改 `defaults` 键的 arm，否则取第 1 个 arm），且文档警示 **dominance 仅看点估计、不证明相当**。
   - **`Deviations` vs. `Not verified`**：工具/团队修订/模型/角色不符、`unenforced` 限额、评判工具或 `model.alias` 不符记入 `Deviations`（`asPlanned: "deviation"`）；缺字段、无角色或评判缺 `model.reported` 记入 `Not verified`（`asPlanned: "not_verified"`）。
   - **`verdicts` 与 `failure.cause`**：`decider.by` 为 `check` 或 `judge`；check 无法运行致 trial `error`，`failure.cause` 取值 `{ not_found(127), not_executable(126), signal(非 Windows 129-192), timeout, prepare_failed, spawn_failed(旧版) }`。
3. **同评判固定与校准**：`judges` 启动时按评分器固定（`scorer.tool` → `defaults.tool`，`model` 原样保留别名，无对应模型报 `judge_model_unavailable`）；套件评分器同工具/模型/阶段共用 1 次调用，但**正确性评分器永不批处理**；若评判工具同时是某 arm 工具则打印自评警示；`calibration` 按 `run id + trial step` 哈希确定性抽样混合任务失败 trial（`store: false`，不入 verdicts 与回归门禁）。[^teamai-benchmarks]
4. **`--fail-on-regression` 3 条优先配对规则与 4 态输出**：
   - 基线锁定 `teamai-reports` 中最新成功、已发布、arm 完全一致（忽略 pulled 修订）、同 `schemaVersion` 的运行（本机 pending 不参与）。
   - 按 `(task, repetition)` 配对，首条命中决定：① 任务文件有改动 → **不比**；② 双方均由评判器判定且 `rubric`/`tool`/`model`/`effort`/`batched` 任一不同 → **不比**；③ 其余（含混合任务一边 check 一边 judge 翻转、`error`/`not_run`/`unscored` 算未通过）→ **比较**。
   - `report.outputs.regression` 输出 4 态：`dropped`（`exit 1`）、`held`、`no_comparable`、`off`。[^teamai-benchmarks]
5. **CI 模板、自建驱动协议与常见错误码**：
   - 指南提供 `.github/workflows/benchmark-tasks.yml`（单/多套件 PR 校验 `benchmark try`、`PROJECT_READ_TOKEN`）、GitHub Actions（`GITHUB_STEP_SUMMARY`）、GitLab CI（`GITLAB_TOKEN` masked）与将回归降级为 `::warning` 的覆写模板。
   - **自建驱动**：直接 `workflow start teamai-benchmark` **必须传 `--timeout`**；`driver.can` 须满足 `workspace` 含 `clone`、`isolation: "sandbox"`、`env`、`setup`、`tools`、`unattended`、`end_turn` 及 `confined`（缺项报 `wait.held[].missing`）；进程剔除 `lease.envScope.withhold` 并注入 `TEAMAI_WORKFLOW_ATTEMPT`；命令缺 `exitCode` 报 `invalid_report`。
   - **核心错误码**：`requirement_unmet`、`team_ref_blocked`、`arm_workflow_unrunnable`、`workflow_namespace_conflict`、`role_unavailable`、`judge_model_unavailable`、`invalid_arguments`、`step_not_found`、`isolated_run`、`benchmark_plan_outdated`、`invoke_denied`、`runtime_failed` / `sandbox_failed`、`invalid_report`、`check_could_not_run`、`judge_tool_unavailable`、`run_ended`。

---

## 关联知识节点

- 导览总纲：[Benchmark、Dashboard、用量上报与评分器指南摘要](teamai-measurement-guides-summary.md) · [默认工作流与默认评分器契约摘要](teamai-workflows-and-scorers-defaults.md)
- 姊妹精编译：[Scorers 指南精编译](teamai-guide-scorers-digest.md) · [Dashboard 指南精编译](teamai-guide-dashboard-digest.md)
- 核心概念与综合：[Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md)

[^teamai-benchmarks]: TeamAI Benchmarks Guide (`raw/teamai-guide-benchmarks.md`).
