---
title: "Scorers 指南精编译（评分器契约、三阶段预判、策略收敛与隔离矩阵）"
type: source-summary
description: "raw/teamai-guide-scorers.md（995 行）逐行精编译：评分器 Frontmatter/目录契约、deliver: pr 三阶段预判、scoring.yaml 收敛与 batch 陷阱、三大默认评分器、--drain/finished-sessions 4 时钟与 9 个覆写拒收码。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/measurement
  - architecture/scorers
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "2d615469ad175c4da6a3858e96896edfed6cf5cb86bfd5ec794a441d68629d64"
sources:
  - id: teamai-scorers
    resource: "/raw/teamai-guide-scorers.md"
    title: "TeamAI Scorers Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T03:15:00Z" }
aliases:
  - "TeamAI Scorers Guide Digest"
  - "scoring.yaml Schema"
x-kc-extends:
  - "/wiki/sources/teamai-measurement-guides-summary.md"
  - "/wiki/sources/teamai-workflows-and-scorers-defaults.md"
x-kc-corroborates:
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
---

# 📥 Scorers 指南精编译（评分器契约、三阶段预判、策略收敛与隔离矩阵）

## TL;DR
- **评分器格式与三阶段预判**：`labels` 限 2–20 项且须跨 `passingScore` 切分，默认 `samplingRate: 25`（工作流 `sampling: all` 全评）；`deliver: pr` 步骤在调用 LLM 前依次执行 `check`（还原 `protect` 防作弊）→ `ci` → `protected` 三阶段预判，任一失败即以 `judge: { kind: "stage" }` 写出零 token 失败标签（含 `check` 永不批处理）。[^teamai-scorers]
- **`scoring.yaml` 收敛与两大致命陷阱**：`sessions` 默认不对称（`attended: off`、`unattended: auto`），退出无人值守需同时修改 `teamai.yaml` 和 `scoring.yaml`；多命名空间 `sessions`/`daily_limit`/`isolation` 取最严，但 **`batch` 冲突直接锁死成员收不到任何评判任务**；此外 `batch: true` 搭配低 `samplingRate` 会因独立抽样导致 10 个评分器触发 ~94% 会话调用，省钱应调低 `daily_limit` 而非 `samplingRate`。[^teamai-scorers]
- **三大默认评分器与全量动作链**：内置 `teamai-routing.md`（`precision = fit/(fit+extra)`、`recall = fit/(fit+missed)`）、`teamai-adoption.md`（读 `recalled/<hash>.md` 前 1,200 字符、30 天日志过期）与 `teamai-correctness.md`；`teamai-finished-sessions` 受 4 个时钟控制（`idle` `10m`–`7d` 默认 `6h`，4 次中断/14 天重试）；`teamai score --drain` 按 6 步管线收尾。[^teamai-scorers]
- **工作流覆写门禁与隔离存储**：`workflows/teamai-score.yaml` 违反契约会触发 9 个 `score_override_*` / `default_override_alias` 拒收码；项目范围永不运行用户级 `teamai-score`；8 工具隔离矩阵细化到 `access: read/full`，标签分散于本地 5 处路径及 `teamai-reports` 分支。[^teamai-scorers]

---

## 核心条款与要点

### 1. 评分器 Frontmatter、目录契约与模型选择

| 字段 / 规则 | 精确约束与解析逻辑 |
| :--- | :--- |
| `labels` & `passingScore` | `labels` 须含 **2–20** 个 `{ value, score, description }`；至少 1 项 `score >= passingScore` 且至少 1 项 `< passingScore` |
| `samplingRate` | `0–100`，**默认 `25`**（跨机确定性抽样；未中签 pass 仍生成 `teamai-score` 运行但无标签结束）。工作流步骤 `scorers: { names, sampling: all }` 强制全评 |
| `tool` | 回退顺序：评分器指定 `tool`（若 driver 提供）→ 被评工作所用工具 → driver 首个工具；未知工具名仅告警。**Benchmark 严格不回退** |
| `stages` | 可选子集 `[check, ci, protected]`（默认全开） |
| `SCORER.md` & `${TEAMAI_SCORER_DIR}` | 扁平 `scorers/<name>.md` 禁引用 `${TEAMAI_SCORER_DIR}`；**默认评分器只能用扁平文件覆写，禁止目录**；目录限 UTF-8、无软链、`<= 1 MB`（违规导致 `pull` 告警且零缓存）；目录内任一文件改动即换 rubric 哈希 |
| 命名空间与校验 | 有效 `scorers/<ns>/<name>.md` 替换根目录同名文件；两个活动命名空间出现同名报错；共享子目录与根目录同名报错；无角色且无项目的成员接收全命名空间；`teamai review --branch` 拒收 `scorers/` 内杂项文件、未知 `scoring.yaml` 键及未映射别名 |
| `model` 解析与 `judge` JSON | 支持 `models/aliases.yaml`（按工具顺序首个映射胜出）或原始模型名；成员 `~` 强走工具默认模型；`teamai models switch` 丢弃 `effort`（Claude 保留 `opus`/`sonnet`/`haiku` 路由）；**CodeBuddy 忽略别名 `effort`**。标签记录 `judge: { kind: "model", tool, model: { requested, reported, alias }, effort: { requested }, isolation, access }` |

---

### 2. 步骤评分、`deliver: pr` 三阶段预判与 Harness 归因

- **`scorers.start: workflow` 同步模式**：设置 `scorers: { names, sampling: all, start: workflow }` 抑制自动派生 `teamai-score`，改由工作流调用 `teamai score subjects --run "$RUN" --step <step>` + `for_each` 调用 `workflow: teamai-score` 供下游分支判断（`steps.score.results[0].outputs.labels[0].outputs.labels[0].label`）；缺下游消费时 `pull` 告警。[^teamai-scorers]
- **`deliver: pr` 三阶段预判管线**：依次检查 ① `check`（全新克隆恢复 `protect` 至起始字节后跑 `check.run`）→ ② `ci`（GitHub check/status 或 GitLab 最新流水线失败）→ ③ `protected`（`protected_path` 步骤失败）。首个失败阶段写出 `< passingScore` 中最高分标签、`decidedBy: "check"|"ci"|"protected"`、`judge: { kind: "stage" }`、`evidenceHash: "sha256:..."`（零 judge token）。全部通过（或无 CI）才由评判器写 `decidedBy: "judge"`；无法运行报 `check_could_not_run`（不打标）；**含 `check` 的评分器永不批处理**。[^teamai-scorers]
- **Harness 归因（`agent` 字段）与证据目录**：每个标签记 `agent`（`v: 1`、`tool.{name,version}`、`model.requested`、`team.{revision,localChanges,selection.{scope,primaryRole,additionalRoles,stepRole}}`、`project.{commit,dirty}`、`teamai`、`driver`、`fingerprint`）。`workflow:` 步骤仅在所有 prompt pass 一致时继承 `agent`；评判器**不可见 `agent`** 且 `agent` 不参与标签去重键；Dashboard 优先按 `stepRole` 否则 `primaryRole` 分组。标签另记 `used.skills`（仅运行时未修改的团队下发 skill）。证据目录含 `evidence.json`、`prompt.md`、`diff.patch`、`repo/`、`transcripts/`、`outputs.json`、`inputs.json`，并按 `env/secrets.yaml` 脱敏。[^teamai-scorers]
- **自建 driver 协议**：`workflow next --prepare` 声明 `can.confined[]`（`{ level, access: "answer"|"read"|"full", tools }`）；`workflow report` 提交 `confined`、`outputs.answer` 与 `used.skills`（格式错误报 `judge_answer_invalid`）。[^teamai-scorers]

---

### 3. `scoring.yaml` 策略收敛与 `daily_limit` / `batch` 陷阱

- **全部 6 个合法键**：`sessions`（bool 或 `{ attended, unattended }`）、`daily_limit`、`skill_routing`、`recall_adoption`、`batch`、`isolation`。[^teamai-scorers]
- **不对称默认值与退出无人值守**：`attended` 默认 **`off`**，`unattended` 默认 **`auto`**（`ask` 在 `attended` 经 `teamai-share-learnings` 提议，在 `unattended` 等同 `off`）。彻底关闭无人值守默认发布+评判，必须在 `teamai.yaml`（`sessions.publish.unattended: off`）和 `scorers/scoring.yaml`（`sessions.unattended: off`）**两边同时关闭**。[^teamai-scorers]
- **4 级独立优先级与单向收敛**：`attended` 与 `unattended` 分别按 ① 成员工作区 `config.yaml` → ② 活动命名空间 `scoring.yaml` → ③ 根目录 `scoring.yaml` → ④ 默认值解析（部分映射逐键下穿）；`~/.teamai/config.yaml` 在工作区未显式设键时作**仅能更严**的全局上限（适用于 `sessions`/`daily_limit`/`skill_routing`/`recall_adoption`/`isolation`）。[^teamai-scorers]
- **命名空间 `batch` 死锁**：多命名空间下 `sessions`/`daily_limit`/`isolation` 取最严，但**若两个活动命名空间配置了冲突的 `batch` 布尔值，成员将完全收不到评判任务**直至修复。`batch` 优先级：`steps[].scorers.batch` > `defaults.scorers.batch` > `scoring.yaml` `batch`；批量调用中**任一评分器返回非法标签即触发全批 `judge_answer_invalid` 零写入**。[^teamai-scorers]
- **`daily_limit` 与 `batch + samplingRate` 数学陷阱**：
  - `daily_limit`（默认 `10`，`0` 关闭）按**数据目录 × 本机日历日**计数：临时 CI 每次新建数据目录按次计；3 个工作区各自计数；同会话批处理算 `1` 次；过期重试计入；人工指定评分器计入但**永不被拒**。
  - **成本误区**：N 个独立 skill 评分器设 `batch: true` + `samplingRate: 25` 时，因逐个独立抽样，10 个评分器仍会在 `1 - 0.75^10 ≈ 94%` 的会话触发评判调用且每次只答约 25%；设 `samplingRate: 100` 同样仅 1 次调用却能答全。**降低批量评分开销应调低 `daily_limit`，而非 `samplingRate`**。[^teamai-scorers]

---

### 4. 三大内置默认评分器与 Recall / Routing 细则

| 默认模板 | 问题名与变量 | 核心规则与公式 |
| :--- | :--- | :--- |
| `scorers/teamai-routing.md` | `teamai:routing:<skill>` 或 `teamai:routing:<ns>:<skill>`；变量 `skill.name` | 4 标签：`fit`(1，在 `skills.used` 且需要)、`idle`(1，不在且不需或由他方完成)、`extra`(0，在且不需)、`missed`(0，需要且未用未代偿)；`precision = fit / (fit + extra)`，`recall = fit / (fit + missed)`；`namespaceUnknown` 跳过；共享 1 次评判调用；**修改 skill `description` 不变 rubric 哈希** |
| `scorers/teamai-adoption.md` | `teamai:adoption:<hash>`；变量 `doc.id`、`doc.path`、`doc.file` | 仅读取知识根下 `.md` 文件 `recalled/<hash>.md` **前 1,200 字符**；`adopted`（`upvote`+`judged_count`）vs `ignored`（仅 `judged_count`）；仅限根会话且每文档最多记 1 次（打开或评判先到者胜，按需重评不重复投票）；锁竞争写 recall 日志延迟结算且 **30 天过期**；`TEAMAI_UPVOTE_JUDGE=1` 已弃用 |
| `scorers/teamai-correctness.md` | `teamai:correctness:<task>`；变量 `task.prompt`、`task.successCriteria` | 见 Benchmarks 指南精编译；默认 `correct(1)` / `incorrect(0)`，禁止读转录 |

> **覆写铁律**：所有默认模板 frontmatter 中的 `{{ ... }}` **必须置于双引号字符串内**（`pull` 会用引号、冒号、换行做模糊解析测试）；读取未提供变量即拒收并回退内置版；它们是模板而非独立评分器，步骤或 `--scorer teamai-routing` 直接引用会失败。[^teamai-scorers]

---

### 5. 全量 CLI 命令、`--drain`、`teamai-finished-sessions` 与覆写门禁

- **按需与试用 CLI**：
  - `teamai score --run <id> [--step <step>] [--pass <n>] --scorer <name>... [--driver none|<drv>] [--batch]`：读 run 起始提交+检出编辑，退出 `1` 于 `judge_pending` / `not_planned` / `evidence_missing` / `check_could_not_run`（`--driver none` 取代 `--queue`）。工作流 pass 手动打标须用 `teamai workflow start teamai-score --driver local --inputs '{"subject":"run:<id>:<step>:<pass>",...,"demand":"named"}'`（`--run --label` 报 `invalid_arguments`）。
  - `teamai score --session <id> [--source <platform>] --scorer <name|./path>... [--label <val>] [--push] [--driver none] [--batch]`：转录截断上限 **200,000 字符**；传本地路径 `./file.md` 或 `SCORER.md` 触发 `teamai-try-scorer`（`store: false` + `control: true` 空跑对照，若空跑也通过则告警提示未真实评判工作）。
  - `teamai score --team-session <archive> [--author <member>] --scorer <name> [--label <val>] [--push]`：配合 `teamai session pull/list` 评判队友已推送会话（优先读 `teamai-reports`，回退旧默认分支）。
  - **人工标注（`--label`）与 Rubric 变更矩阵**：`--label` 限单个评分器、Agent 会话内报 `invoke_denied`（检测 `CLAUDE_CODE_SESSION_ID` 等变量）、多人工最新覆盖、与模型标签共存。修改 prompt/描述 → 旧人工标签**仍配对**；重命名标签 `value` → **断配需重标**；改 `passingScore`/分值 → **保留旧 `passed` 布尔值需重标**。[^teamai-scorers]
- **`teamai-finished-sessions` 4 时钟与 `teamai score --drain` 6 步管线**：
  - `workflows/teamai-finished-sessions/params.yaml` `idle` 默认 `6h`（合法 **`10m`–`7d`**），运行超时 `30m`，`share-session` 评分超时 `30m`，**过期重试上限 4 次且限 14 天内**（复原标记评分器、不重抽样）；人工执行可传入 `publish: policy|always|never`（Agent 传非 `policy` 报 `policy_override_refused`）。
  - `teamai score --drain` 6 步：① 标定无人值守完成会话 → ② 跑 `teamai-finished-sessions` → ③ 发布待传标签/`deliver: publish`/未传运行 → ④ 脱敏归档步骤会话与 `out/` 产物（文本白名单 **1 MiB/文件、10 MiB/步**；非文本/非 UTF-8/`> 64 MiB` **仅传元数据**；最多 **100 文件**；循环覆盖/删除旧轮文件）→ ⑤ 上报 `stats/<member>.yaml` → ⑥ 打印待决状态。非无人值守 shell 需加 `TEAMAI_MODE=unattended`。本地无待办退出 `0`，发布/评判失败退出 `1`（评判失败不再重试）。[^teamai-scorers]
- **`workflows/teamai-score.yaml` 覆写 9 个拒收码与递归禁令**：
  - 9 个拒收码：`score_override_contract`、`score_override_command`、`score_override_workflow_step`、`score_override_prompt`、`score_override_confined_dir`、`score_override_judge_prompt`、`score_override_publish`、`score_override_step_missing`、`default_override_alias`。**项目范围永不运行用户级 `teamai-score`**。
  - 步骤调用 `teamai-score` 或 `teamai-finished-sessions` 时自身再配 `scorers:` 会触发 `judging_scored` 拒收；嵌入 `teamai-score` 默认 **336h 超时**，必须设较短步骤 `timeout` 并配 `continue_on_failure: true`（`skill` 驱动缺工具/模型立即以 `confined_unoffered`/`cancelled` 退出）。[^teamai-scorers]

---

### 6. 隔离矩阵、存储路径与运维排坑

| 工具 | 隔离级别 | `access` | 特殊行为与限制 |
| :--- | :--- | :--- | :--- |
| **Claude Code `2.1.308`** | `verified` | `read` | `--restricted` 仅 Read/Grep/Glob、禁 MCP、不存会话 |
| **codex-cli `0.163.0`** | `verified` | `read` | 临时主目录、仅读证据、禁网禁写 |
| **OpenCode `v2.1.2`** | 条件 `verified` | `read` | 仅不在 git/hg 检出内为 `verified`，用后删会话 |
| **Antigravity CLI** | `best-effort` | `read` | `agy` 沙箱 `plan` 模式只读，但**对话会留在 `agy` 历史** |
| **CodeBuddy / WorkBuddy** | `best-effort` | `full` | 仍列出约 70 个工具；未登录报 `judge_tool_unavailable` |
| **Cursor CLI** | `best-effort` | `full` | 只读/ask 模式，可能留存本地历史 |
| **Pi Coding Agent** | `best-effort` | `full` | 仅 read/grep/find/ls、无扩展/skill/会话保存，仍属 `best-effort` |

> 其他版本工具自动降级为 `best-effort`；未知 `isolation` 值 Fail-Closed 视为 `verified` 并告警；提示词一律经 stdin 或文件传递。[^teamai-scorers]

- **5 个存储路径与成本差异**：`<dataHome>/scores/labels.jsonl`、`<dataHome>/scores/reasoning/`（永不发布）、`<dataHome>/scores/raw/`（失败输出，下次覆盖）、`<dataHome>/sessions/captures/`（会话文件消失 1 天后清理）、`<dataHome>/scores/pending/`（待发件箱）；远端 `teamai-reports` `scores/<member>/<YYYY-MM>.jsonl` 按 `(scorer, rubric, subject, judge)` 去重保留最新（`judge` = `human` 或 `(tool, model)`）。本地统计每次评判尝试成本，已发布成员统计仅计产出标签的尝试。[^teamai-scorers]
- **高频排坑**：① Windows 下分离进程 `teamai-finished-sessions` 读不到仅在当前 shell 导出的凭据/URL（须存入工具登录态、用户环境变量或 `settings.json` `env`）；② 启用 `scoring.sessions` 前务必升级本机（含 driver 内置的）旧版 `teamai` CLI，否则旧 CLI 抢占租约时会删掉会话租约的 rubric；③ HTTP 团队仓库缺 `teamai-reports`，`score --push` 报 `unsupported_repo`。[^teamai-scorers]

---

## 关联知识节点

- 导览总纲：[Benchmark、Dashboard、用量上报与评分器指南摘要](teamai-measurement-guides-summary.md) · [默认工作流与默认评分器契约摘要](teamai-workflows-and-scorers-defaults.md)
- 姊妹精编译：[Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [Dashboard 指南精编译](teamai-guide-dashboard-digest.md)
- 核心概念与治理：[Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)

[^teamai-scorers]: TeamAI Scorers Guide (`raw/teamai-guide-scorers.md`).
