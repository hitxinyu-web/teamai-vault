---
title: "Workflow 进阶指南精编译（隔离运行、限制契约、finally 关卡与自定义驱动）"
type: source-summary
description: "raw/teamai-guide-workflow-advanced.md（2,170 行）逐行精编译：并行/for_each/循环/finally 语义、clone 与 role/isolated_run/private、requires 与严格限额、自定义驱动 --prepare/confined 协议与 fleet 分布式运行时。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/workflows
  - architecture/runtime-protocol
  - depth/l3-principles
  - diataxis/reference
status: stable
source_sha256: "9ea6b1c95daf109e4afb86eccfc71cea851200a1d90706b4c9e898b4e27b7b6c"
sources:
  - id: teamai-workflow-advanced
    resource: "/raw/teamai-guide-workflow-advanced.md"
    title: "TeamAI Advanced Workflow Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:05:00Z" }
aliases:
  - "TeamAI Workflow Advanced Digest"
  - "Isolated Workflow & Custom Drivers"
x-kc-extends:
  - "/wiki/sources/teamai-guide-workflow-digest.md"
  - "/wiki/concepts/step-runtime-protocol.md"
x-kc-corroborates:
  - "/wiki/sources/teamai-guide-benchmarks-digest.md"
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
---

# 📥 Workflow 进阶指南精编译（隔离运行、限制契约、finally 关卡与自定义驱动）

## TL;DR
- **并发控制、循环、动态工作流与 `finally` 关卡**：支持多租约并行（本地默认 `max_parallel: 1`，无 `workspace: new` 的命令/问答步自动串行；`SIGTERM` 后 5 秒 `SIGKILL`）、`for_each`（`after` 依赖成环报 `item_cycle`）、步骤/工作流级 `loop` + `break`、`workflow: { from }`（隔离运行，禁含密钥/嵌套 `from`/`finally`/`prompt_file`）与 **`finally` 关卡**（仅允许只读命令步，最多跑 **10 分钟**，失败不改主运行结局，不可被子工作流使用）。[^teamai-workflow-advanced]
- **`clone`、`role`、`isolated_run` 与 `private: true`**：`workspace: { clone: { commit, repo?, team } }` 在无 remote 隔离克隆中执行（按克隆 `team.revision` 校验 `manifest/members.yaml` 与 `manifest/roles.yaml`，记入 `agent.team.selection.stepRole`）；含 `clone`、`from` 或 `private: true` 的运行强制成为 **`isolated_run`**（禁 `publish`、`resume --claim` 与 `retry`，记录带 `isolated: true` 且不计入团队总量）。[^teamai-workflow-advanced]
- **`requires`、`strict: true` 与未强制 (`unenforced`) 契约**：`defaults.requires` 继承规则为替换 `network`/`isolation`（受外层 `strict: true` 下限约束）、合并 `env`/`labels`、只增不减 `host: true`。严格 `isolation: sandbox` 扣留 8 个凭据变量（`pull` 亦拒收内步直接 `requires.env` 索取它们）；`permissions: unattended` 必配严格沙箱（否则报 `unattended_unsandboxed`），并向 5 类 CLI 注入各自免审批参数。[^teamai-workflow-advanced]
- **自定义驱动、`--prepare`、`confined` 与 `fleet` 运行时**：详解 `workflow next [--prepare [--attempt] [--adopt]]`、`driver.can` 全能力矩阵、`result.json` `changed`（漏报触发 `unreported_changes`）、`can.confined` 校验，以及 `drivers/` / `runtimes/` 查找优先级、`through` 组合、`fleet` 异地执行（`stale_after >= 23s` 默认 `30m`）与 429 用量上限 6 小时挂起机制。[^teamai-workflow-advanced]

---

## 核心条款与要点

### 1. 高级流控：并行、`for_each`、循环、`from`、`answer` 与 `finally`

- **并行与超时**：`workflows.max_parallel`（默认 `1`）同时封顶同一运行在本机所有驱动持有的并发租约数；`workflows.idle_timeout` 超时无输出杀死流式工具报 `tool_failed`（非 duration 格式报 `tool_unconfigured`）。先到达的 `end`（按 revision 排序、同 revision 按声明顺序）立即取消其余未完成步骤（`lease_cancelled`、`outcome == 'cancelled'`）。[^teamai-workflow-advanced]
- **部分失败与 `for_each`**：命令退出码 **`65`（`EX_DATAERR`）** 记为 `failure.code: input_rejected`，其余非零为 `command_failed`；`for_each` 步仅有 `results`/`branches` 而无 `outputs`（成环报 `item_cycle`、非列表/重复 ID 报 `invalid_items`），且不可与 `loop`/`end`/`break`/`approve`/`choose` 混用；`command` 字段不可写模板，须通过 `env` 传入 `{{ item }}`。[^teamai-workflow-advanced]
- **`loop` 与 `from`**：步骤级 `loop` 与工作流级 `loop`（配 `break`）在 `pull` 阶段即静态校验边界；`steps.<id>.passes` 按 1-based 索引记录。`workflow: { from: <step> }` 在产出步上报后按 `workflow start` 同级校验并锁定包，但禁含密钥、嵌套 `from`、`prompt_file`/`answer_file`、`finally`、无严格沙箱的 `unattended` 或 `--driver host` 不支持步骤（违规致产出步报 `invalid_output` 或 `requirement_unmet`）。[^teamai-workflow-advanced]
- **`answer` / `writes` / `finally`**：`answer` 为只读单次 AI 问答（修改工作区报 `read_only_dirty`）；命令步可通过 `writes` 白名单声明允许写盘路径（路径逃逸报 `invalid_template`）；`finally` 步骤仅可设 `id`/`needs`/`if`/`command`/`env`/`output`/`timeout`（禁 `continue_on_failure`），主流程结束后最多运行 **10 分钟**，`done.outputs` 在 `finally` 之后解析，**`finally` 失败永不改变主运行结局**。[^teamai-workflow-advanced]

---

### 2. `clone`、`role`、`isolated_run` 与 `private: true`

- **`clone` 隔离与 `role` 规则**：`workspace: { clone: { commit, repo?, team } }` 使用只读缓存与去钩子克隆（永不推送）；`team.selection` 若与 `revision` 处 `manifest/members.yaml` 冲突则报 `clone_prepare_failed`。工作树/克隆的 `role` 记入 `checkout-roles.json` 与 `agent.team.selection.stepRole`（不采信驱动自报），并由 `driver.can.role: true` + `next --prepare` 门槛把关（缺任一或工具读克隆外知识报 `role_unavailable`；跨角色续接会话报 `bad_session`；不合法位置报 `bad_role`）。[^teamai-workflow-advanced]
- **`isolated_run` 与 `private: true`**：打开 `clone`、运行 `workflow: { from }` 或从 `private: true` 工作流启动时，运行标记 `isolated: true`：禁止 `workflow publish`、`resume --claim`（报 `isolated_run`）及 `workflow retry`，且从工作流汇总统计中排除。有未完 `private: true` 步骤挂起时同样禁止 `publish`/`claim`（报 `private_open`）。[^teamai-workflow-advanced]

---

### 3. `requires`、`limits`、`strict: true` 与本机策略门禁

| 键 / 策略 | 精确行为与约束 | 驱动不满足或违规时处置 |
| :--- | :--- | :--- |
| `requires.env` | 仅注入声明的环境变量名；宿主机缺值报 `missing_env`；与密钥/自身 `env:` 重名报 `env_conflict` | 扣留其他步键；驱动缺能力则等待 |
| `requires.network` / `isolation` | `network: false` 或 `isolation: none / worktree / sandbox`；外层 `strict: true` 锁死下限且沙箱严格扣留 8 个凭据变量（`pull` 亦拒收内步直接索取） | 无 `strict` 时降级运行并记入 `unenforced`；`--driver local` 无法满足严格要求直接拒启（`requirement_unmet`） |
| `requires.labels` / `host: true` | `labels` 需驱动或本机 `workflows.labels` 自声明全匹配；`host: true` 强制留在本机执行且不可被内层关闭 | 无合适驱动或唯一驱动缺失时直接报 `requirement_unmet` |
| `setup` | 步前在各新工作区执行，仅获自身 `requires.env` | 退出非零 `setup_failed`、改跟踪文件 `setup_dirty`、泄密 `setup_secret`（删除工作区） |
| `timeout` / `budget` / `max_turns` | `timeout` 含 `--timeout` 截断；`budget: { tokens }` 超限报 `budget_exceeded`（缺 token 报 `budget_unmeasured`）；`max_turns` 仅本地 headless Claude 生效 | 配 `on_limit: end_turn` 触限后以 `status: succeeded` + `limit` 交出成果继续下游；不支持则入 `unenforced` |
| `permissions: "unattended"` | 必须位于严格 `sandbox`（或 `--sandbox`/`workflows.sandbox: true`）下，否则报 `unattended_unsandboxed` | 按工具传 `--permission-mode bypassPermissions`（Claude/CodeBuddy/WorkBuddy）、`--dangerously-bypass-approvals-and-sandbox`（Codex）、`--auto`（OpenCode）、`--dangerously-skip-permissions`（agy）；未知工具报 `tool_unavailable` |
| `workflows.allow` & 脱敏 | `~/.teamai/config.yaml` 中 `allow.network: false` 与 `allow.env: [...]` 非法配置会**锁死全部工作流命令**；所有日志/记录自动将密钥替换为 `<REDACTED:KEY>`（`<8` 字符整词匹配、`<4` 字符不检查并告警），输入含密钥值报 `invalid_inputs` | 所有运行时被本机策略挡住时运行停止并报 `busy` |

---

### 4. 自定义驱动、`--prepare`、`confined` 与 `fleet` 分布式运行时

- **`workflow next` 全协议**：载荷包含 `driver.{kind, machine, workspace, can}`、`running[]`、`queued[]`（重置超时并返回 `deadlines`）、`canTakeLease`、`autoApprove`、`claim`、`runMode`；响应必含 `cancelled[]`。`driver.can` 覆盖 `hitl`、`exec`（省略默认 true）、`workspace`、`env`（`true` 或 `"commands"`）、`setup`、`tokens`、`max_turns`、`network`、`isolation`、`tools`、`end_turn`、`unattended`、`role`、`confined[]`。[^teamai-workflow-advanced]
- **工作区 Git 规范与 `--prepare`**：
  - 非 `--prepare` 驱动须在启动前 `git cat-file -e` 并抓取 `refs/heads/teamai/<run>/*`（缺失报 `workspace_base`），并在报告前推送分支（即使步骤失败）。
  - `--prepare [--attempt] [--adopt <dir>]` 由 TeamAI 创建/领养 worktree 或准备克隆；子代理提示词须把改动路径写入 `attempts/<attempt>/out/result.json` 的 `changed` 数组，漏报可提交修改即失败 `unreported_changes`（不提交推送）；发送 `--prepare` attempt 的 `changes`/`read` 给 `report` 会触发 `invalid_report`；`report` 须精确匹配 leased `revision`（否则 `stale_revision`）。
  - 所有进程均注入 `TEAMAI_WORKFLOW_ATTEMPT=<run>/<attempt>` 并剔除 `lease.envScope.withhold`。[^teamai-workflow-advanced]
- **`drivers/`、`runtimes/` 组合、`fleet` 与用量限流**：
  - 查找优先级：`host`（禁覆写）→ `~/.teamai/drivers|runtimes/`（`--next` 不读个人 `drivers/`）→ 团队仓及命名空间 → 用户级团队仓 → 内置 `teamai-*`（`local`/`none`/`skill`/`fleet` 为保留名不可覆写）。团队运行时须经本机信任（`~/.teamai/trust/runtimes.json`），无人值守未信任报 `runtime_not_accepted`；含软链报 `driver_invalid`/`runtime_not_found`。
  - `through` 允许外层准备环境、内层启动应用（如 `t3`/`paseo` 经 `sandbox`）；`fleet` 禁配 `through`，支持 `pool`、`stale_after`（默认 `30m`，最短 `23s`）与 `wake`；Codex 登录凭证受本机全局单 attempt 锁保护。遇到 429/配额限流触发 `usage_limited` 时，无人值守模式挂起等待至多 **6 小时**后交出或结束。[^teamai-workflow-advanced]

---

## 关联知识节点

- 基础工作流与核心概念：[Workflow 基础指南精编译](teamai-guide-workflow-digest.md) · [步骤运行时协议 v1 (Step Runtime Protocol)](../concepts/step-runtime-protocol.md) · [Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md)
- 沙箱与安全边界：[Sandbox 运行时指南精编译](teamai-guide-runtime-sandbox-digest.md) · [Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)

[^teamai-workflow-advanced]: TeamAI Advanced Workflow Guide (`raw/teamai-guide-workflow-advanced.md`).
