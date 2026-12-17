---
title: "Workflow 基础指南精编译（声明式编排、运行模式、默认工作流与跨机交接）"
type: source-summary
description: "raw/teamai-guide-workflow.md（1,534 行）逐行精编译：声明式 YAML 完整 Schema、5 种 workspace 模式、attended/unattended 与审批模式、21 个内置默认工作流契约、teamai-reports 记录与跨机交接协议。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/workflows
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "69a1f48d6f6e8e26248d1e37174a62273c73732c7a9ecfa513069810fa076bf9"
sources:
  - id: teamai-workflow
    resource: "/raw/teamai-guide-workflow.md"
    title: "TeamAI Workflow Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:05:00Z" }
aliases:
  - "TeamAI Workflow Guide Digest"
  - "Workflow YAML Basics"
x-kc-extends:
  - "/wiki/sources/teamai-workflows-and-scorers-defaults.md"
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
x-kc-corroborates:
  - "/wiki/sources/teamai-guide-scorers-digest.md"
  - "/wiki/sources/teamai-guide-dashboard-digest.md"
---

# 📥 Workflow 基础指南精编译（声明式编排、运行模式、默认工作流与跨机交接）

## TL;DR
- **工作流与文件夹契约**：支持单文件 `workflows/<name>.yaml` 与文件夹 `workflows/<name>/WORKFLOW.yaml`（严格区分大小写，UTF-8、无软链、`<= 1 MB`，注入 `$TEAMAI_WORKFLOW_DIR`）；同名文件与文件夹共存导致无一可运行；`needs`（首步后必填）、`if`（严禁恒假/跨非依赖读取）、`ends`（全部结局须被引用）与 `alias`（冲突报 `alias_conflict`）共同构成静态校验门禁。[^teamai-workflow]
- **5 种 `workspace` 与双通道 `deliver`**：支持只读（默认，改文件报 `read_only_dirty`）、`read-only`、`new`（每步/每项独立 `teamai/<run>/...` 分支，禁 hook 提交）、`continue`、`{ team: { branch } }`（PR 分支或仅推 `teamai-reports`/`teamai-learnings` 的 `deliver: publish`）与 `{ confined: <dir> }`（配 `confined.json`）。`deliver: pr` 自动核验 GitHub/GitLab/TGit/GitCode 受保护路径（`protected_path`），`deliver: publish` 在离线或冲突时入 `<dataHome>/data-branches/<branch>/pending/` 队列。[^teamai-workflow]
- **运行模式、审批与工具优先级**：运行模式按 `TEAMAI_MODE` → `CI` → 默认 `attended` 解析；`invoke`（默认 `deny`）与 `approve: { required: true }` 严格隔离 Agent 越权（`agent_in_path` / `unattended_denied` / `confirm_needed`）；AI 工具按 7 级优先级解析（步骤 `tool:` → `--tools` → `workflows.tools.<agent>` → `TEAMAI_AI_TOOL` → `workflows.tools.default` → 工作区 `ai.tool` → 全局 `ai.tool`）。[^teamai-workflow]
- **21 个默认工作流、记录与跨机交接**：完整覆盖会话/记忆/代码图谱/MR/评分/基准/自改进内置工作流及其覆写契约（如 `teamai-share-session` 须保留 5 项输入、`teamai-score` 禁跑用户级）；`workflows/runs/<run>.json` 与 `teamai workflow publish`/`resume --claim`/`--next` 实现状态保留（`workflows.retention` 默认 `14d`）与跨机接手。[^teamai-workflow]

---

## 核心条款与要点

### 1. Workflow YAML 核心 Schema 与文件夹规则

- **文件形态与文件夹上限**：`workflows/<name>.yaml` 或 `workflows/<name>/WORKFLOW.yaml`（命名空间 `workflows/<ns>/<name>/WORKFLOW.yaml`；小写 `workflow.yaml` 会被当成名为 `workflow` 的单文件）。文件夹限 UTF-8、无软链、`<= 1 MB`；`teamai-` 前缀文件夹仅允许用于覆写同名内置默认工作流。[^teamai-workflow]
- **顶层字段**：`schemaVersion: v1alpha1`、`name`（须匹配文件名/目录名）、`description`、`alias`（`>= v0.28.0`，单 token；碰撞报 `alias_conflict`）、`invoke`（`allow` / `ask` / `deny`，默认 `deny`）、`inputs`（`string`/`number`/`boolean`/字面量联合/`object`/`[type]`，缺 `defaults.inputs` 时全必填，错缺报 `invalid_inputs`）、`defaults`（`model` / `inputs` / `role` / `scorers`）、`ends`（`{ <name>: succeeded / failed }`，所有声明结局必须被步骤引用）、`outputs`（子工作流向上传递，支持 `steps.<id>.pr`）、`workspace`（顶层仅接受 `new`）、`steps`。[^teamai-workflow]
- **步骤核心字段与动作互斥**：
  - `id`（必填且**不可含 `.`**）；动作四选一互斥：`command`（`env:` 仅限命令步，`command` 自身禁模板，执行走 `sh` 或 Git Bash 回退 `cmd.exe`，含 `$TEAMAI_RUN_DIR`）、`prompt` / `prompt_file`（禁 `..` 与软链）、`workflow`（名或内联 `{ steps, ends?, outputs? }`）。
  - `needs`（首步之后每步必填，`needs: []` 开并行支线；禁依赖纯 `end` 步）、`if`（支持 `==`/`!=`/`<`/`<=`/`>`/`>=`/`&&`/`||`/`!`/`()` 与 `length`/`any`/`all`/`filter`；严格相等 `'1' == 1` 为假；仅可读直接/传递依赖输出；恒假致无可用版本）。
  - `output`（提示步生成 JSON Schema 强约束全字段；命令步仅解析合法 JSON stdout，其余日志留本机前 200 行脱敏；禁用于 `workflow:` 调用步）。
  - `with`（向命名子工作流传参或向 `prompt` 传 `{{ with.<name> }}`；**唯一 `{{ ... }}` 字符串保留原 JSON 类型**，其余插值转文本）。
  - `for_each`（`max_parallel`、`after`；与 `workspace: new` 合用每项独立分支与 PR；禁配 `confined`/`team.branch`）、`loop`（`{ back_to, max_iterations }`，耗尽报 `loop_exhausted`）、`continue_on_failure`、`timeout`、`budget`（耗尽报 `budget_exceeded`）、`requires`（`env`/`labels`/`{ isolation: sandbox, strict: true }`）、`scorers`、`session`（`continue` / `{ from }`，跨角色报 `bad_session`）、`role`（跨角色继续报 `bad_role`）、`interactive`、`approve`（`{ message, required? }`）、`choose`（`{ message, options, default? }`）、`end`。
- **模板转义规则**：`${{ ... }}` 原样保留不求值，`$ {{ ... }}` 求值，`\{{ ... }}` 渲染字面 `{{ ... }}`。[^teamai-workflow]

---

### 2. `workspace` 与 `deliver` 契约矩阵

| `workspace` 模式 | 核心隔离与 Git 行为 | 禁止组合 / 典型报错 |
| :--- | :--- | :--- |
| 省略（默认只读） | 在当前检出运行；若退出 `0` 但改了跟踪文件/权限/子模块/索引/HEAD 即报 `read_only_dirty`；嵌套内层时保存改动至 `refs/teamai/kept/<attempt>` | — |
| `read-only` | 显式只读（覆盖交互提示的编辑保留） | 不可调用顶层 `workspace: new` 工作流 |
| `new` | 独立 worktree 分支 `teamai/<run>/<step>/p<pass>`，按 `needs` 顺序合并（命令冲突报 `merge_conflict`），禁 hook 提交推送 | 切离分支报 `workspace_base`；推失败报 `push_failed` |
| `continue` | 延续外层 `workflow` 的 `new` 分支 | 顶层无外层 `new` 报 `workspace_base` |
| `{ team: { branch } }` | 克隆团队仓库；`deliver: pr` 基于默认分支合并/建分支；`deliver: publish` 仅限 `teamai-reports`/`teamai-learnings`（第 2 路径段须为本人用户名） | 改 pull 外路径/软链/非法 `SUITE.yaml` 报 `push_failed`；非数据分支配 `publish` 报 `bad_delivery` |
| `{ confined: <dir> }` | 提示步专属，相对 `$TEAMAI_RUN_DIR`，须含 `confined.json`（`level`、`prefer`/`require`、`schema`） | 禁配命令/`workflow`/`for_each`/`scorers`/`requires.env`/`agent`/`tool`/`session`/`role`/`interactive`/`deliver` |

- **`deliver: pr` 细节**：支持 GitHub / GitLab / TGit / GitCode（通用 Git / CNB 失败并给分支信息）；若无新 commit 则成功且 `steps.<id>.pr` 为 `null`；改动 CI 配置、hooks、`AGENTS.md`、`CLAUDE.md` 或工具规则/MCP 文件触发 `protected_path`；`changes.pr_url` 限 `https` 无凭据 `<= 512` 字符且核验 origin 域名。[^teamai-workflow]
- **`deliver: publish` 兜底**：离线、锁占用、HTTP 仓库或远端冲突时不阻断，暂存补丁至 `<dataHome>/data-branches/<branch>/pending/`，下次 `pull` / `score --push` / `score --drain` 自动刷入。[^teamai-workflow]

---

### 3. 运行模式、审批、`--driver` 与 7 级工具解析

- **运行模式**：`TEAMAI_MODE`（`attended`/`unattended`）→ `CI`（非 `0`/`false` 即 `unattended`）→ 默认 `attended`。无人值守模式下 `invoke: ask` 即便是加了 `--confirmed` 也报 `unattended_denied`；遇到 `interactive`、`approve: { required: true }` 或无 `default` 的 `choose` 时自动发布至 `teamai-reports` 作 `handoff` 并以 `0` 退出（`--hitl person` 在无人值守下报 `invalid_arguments`）。[^teamai-workflow]
- **审批与确认防线**：`--hitl person|recommend`（skill 默认 `recommend`）、`--auto-approve`。对 `approve: { required: true }` 使用任何 Agent 来源（`--driver skill`、Agent 内启动 Dashboard、带会话环境变量进程）均报 `agent_in_path`；Agent 调用 `invoke: ask` 缺 `--confirmed` 报 `confirm_needed`（`resume --claim --confirmed` 仅覆盖 `owner_active`，仍需二次确认 `ask`）。[^teamai-workflow]
- **驱动模式**：`local`（受 `workflows.max_parallel` 限制）、`skill`（`env: "commands"`，不提供 `tokens`/`max_turns`/`network`/`unattended`；支持 `--parallel`/`--hitl`/`--auto-approve`/`--no-judge`/`--takeover`）、`host`（无 AI 步骤时后台驱动）、`t3` / `paseo`（存在 `T3CODE_THREAD_ID` 或 `PASEO_AGENT_ID` 时，后者优先，在 `max_parallel` 外保持会话槽）、省略 `--driver` 仅创建运行。[^teamai-workflow]
- **AI 工具 7 级解析**：步骤 `tool:` → `--tools` → `workflows.tools.<agent>` → `TEAMAI_AI_TOOL` → `workflows.tools.default` → 工作区 `ai.tool` → `~/.teamai/config.yaml` `ai.tool`（支持 10 工具：`claude`/`claude-internal`/`tclaude`/`codex`/`codex-internal`/`tcodex`/`opencode`/`codebuddy`/`workbuddy`/`agy`）。[^teamai-workflow]

---

### 4. 内置默认工作流目录、覆写契约与跨机交接

- **21 个内置默认工作流**（含 6 个文件夹形态包工作流 `teamai-finished-sessions`、`teamai-import-from-mr`、`teamai-codebase-deep-enrich`、`teamai-import-from-repo`、`teamai-promote-learning`、`teamai-draft-learning-updates`）：涵盖 `teamai-share-learnings`、`teamai-share-session`、`teamai-share-learnings-from-sessions`、`teamai-score`（`invoke: deny`）、`teamai-try-scorer`（`private`）、`teamai-new-scorer`、`teamai-codebase-enrich`、`teamai-import-rules`、`teamai-import-from-iwiki`、`teamai-ci-extract-mr`、`teamai-import-learnings`、`teamai-benchmark`、`teamai-self-improvement`、`teamai-session-to-task`、`teamai-sessions-to-tasks`。[^teamai-workflow]
- **覆写优先级与特殊契约**：项目团队文件 → 用户级团队文件（`teamai-score` 除外）→ 内置默认。命名空间冲突报 `workflow_namespace_conflict`；覆写 `teamai-share-session` 须完整保留 5 项输入（`session`/`source`/`publish`/`scorers`/`demand: auto|named`），否则 `teamai-share-learnings` 拒启；文件夹默认工作流支持按文件增量覆写（但含不同 `teamaiVersion` 不可跨版本 `resume`，报 `definition_mismatch`）；`TEAMAI_WORKFLOW_ATTEMPT` 或位于 `.teamai/workflow-worktrees` / `teamai/<run>/...` 分支时禁止嵌套变更工作流（`nested_workflow`）。[^teamai-workflow]
- **运行记录、分支清理与跨机交接**：运行 ID 为 `r` + 16 位 hex；`workflows/runs/<run>.json` 严格白名单脱敏发布（不传提示词/输入输出/diff/密钥/本机路径/会话 ID），每 20 分钟自动检查点一次。成功运行仅保留 PR 分支与末次分支，`workflows.retention`（默认 `14d`）到期后由 `teamai doctor --fix` 清理。`workflow publish <run> [--sessions]` 挂出运行，`workflow resume [<run>] [--claim] [--next]` 跨机认领（`--next` 自动跳过缺环境变量/工具/标签/严格沙箱或无人值守需人审批的运行）。[^teamai-workflow]
- **退出码与核心错误码**：`workflow start`（local）失败/取消退出 `1`，成功或无人值守交接退出 `0`；`review --branch` 有非法工作流或未映射模型别名退出 `1`；常用错误码含 `invalid_inputs`、`alias_conflict`、`read_only_dirty`、`protected_path`、`owner_active`、`not_owner`、`branch_diverged`、`branches_not_restored`、`stale_revision`、`wrong_attempt`、`wrong_driver`、`run_expired`、`run_offered` 等 40+ 项。[^teamai-workflow]

---

## 关联知识节点

- 源摘要与概念：[默认工作流与默认评分器契约摘要](teamai-workflows-and-scorers-defaults.md) · [Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [Workflow 进阶指南精编译](teamai-guide-workflow-advanced-digest.md)
- 量化与看板：[Scorers 指南精编译](teamai-guide-scorers-digest.md) · [Dashboard 指南精编译](teamai-guide-dashboard-digest.md) · [Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md)

[^teamai-workflow]: TeamAI Workflow Guide (`raw/teamai-guide-workflow.md`).
