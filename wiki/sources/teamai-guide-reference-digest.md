---
title: "Reference 配置参考精编译（成员设置、环境变量、优先级与本地目录契约）"
type: source-summary
description: "raw/teamai-guide-reference.md（462 行）逐行精编译：teamai.yaml 与本地 config.yaml 全量键值、5 级成员设置解析与单向收敛、Webhook 与自定义工具实例 tools/、全量环境变量及 ~/.teamai 本地文件布局。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/configuration
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "f99c7bbc62221c6bdffad3e6921faa1901d9fd25d411589e5947c7eb201bb861"
sources:
  - id: teamai-reference
    resource: "/raw/teamai-guide-reference.md"
    title: "TeamAI Reference Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:05:00Z" }
aliases:
  - "TeamAI Reference Digest"
  - "Member Settings & Env Vars"
x-kc-extends:
  - "/wiki/concepts/layered-distribution-and-scopes.md"
x-kc-corroborates:
  - "/wiki/sources/teamai-guide-benchmarks-digest.md"
  - "/wiki/sources/teamai-guide-scorers-digest.md"
  - "/wiki/sources/teamai-guide-dashboard-digest.md"
  - "/wiki/sources/teamai-guide-reporting-digest.md"
---

# 📥 Reference 配置参考精编译（成员设置、环境变量、优先级与本地目录契约）

## TL;DR
- **5 级成员设置解析与 3 类特殊求值规则**：成员设置按「环境变量 / CLI 标志 → 当前安装配置（`~/.teamai/projects/<slug>/config.yaml` 或 `user` 级）→ 本机全局 `~/.teamai/config.yaml`（即使无 `user` 安装也生效）→ 团队 `teamai.yaml` / `scorers/scoring.yaml` → 内置默认」解析。`workflows.tools`、`workflows.allow`、`modelAliases` **按子键独立叠加**；`scoring` 在全局 `~/.teamai/config.yaml` **只能收紧不能放开**；`updatePolicy`、`updateOtherInstallations`、`autoCompactTokens` 为**全机单作用域键**（优先取 `user` 作用域，否则当前作用域）。[^teamai-reference]
- **安装专属键 vs. 成员设置严格隔离**：`repo.localPath`、`repo.remote`、`username`、`scope`（`project` 视同 `workspace`）、`projectRoot`、`inheritUserScope`、`gitExcludeEnabled`、`toolRoots` 仅属于单次安装，写在非安装态的 `~/.teamai/config.yaml` 中将被**忽略**并由 `teamai doctor` 报出；保存配置绝不会把本机默认值抄进工作区 `config.yaml`。[^teamai-reference]
- **团队工具实例（`tools/`）与模型目录**：`tools/<name>.yaml` 仅可扩展 `claude` 或 `codex`（限 `command`/`home`/`paths`），带 `command` 的实例须本机信任（`~/.teamai/trust/tools.json`，无人值守未信任报 `tool_not_accepted`），且**禁止**将 `home.env` 设为 `CLAUDE_CONFIG_DIR` / `CODEX_HOME`；Webhook 支持 `json` / `feishu` / `wecom`（带 `X-TeamAI-Signature` HMAC 且绝不外发参数/输出）；`agy` 模型切换仅写入 `~/.teamai/models/agy-env.sh` 的 `agy()` 函数而不污染全局 `gemini` CLI。[^teamai-reference]
- **环境变量、工具主目录注册表与异常拦截**：覆盖 20+ 工具主目录迁移变量、`~/.teamai/tool-homes.json`（`doctor` 校验是否存在及是否与当前 shell 一致）及 `workflows.allow` 非法配置锁死工作流、ZCode `hooks.maxOutputBytes`（默认 `32768`）与 Kiro V3/2.x hook 检查。[^teamai-reference]

---

## 核心条款与要点

### 1. 远端 `teamai.yaml` 与本地 `config.yaml` 完整配置参考

#### A. 远端团队配置（`teamai.yaml`）
| 键名 | 类型 / 允许值 | 说明与特殊行为 |
| :--- | :--- | :--- |
| `team` / `description` / `repo` / `provider` | 字符串 / URL | 团队标识、仓库地址与 Git 托管商（如 `github`） |
| `language` | `en` / `zh`（可选） | `en` 纯英文；省略或 `zh` 为双语 recall 规则/TodoWrite/MR 提示，`zh` 摩擦提醒用中文 |
| `scope` | — | **写在 `teamai.yaml` 中直接被忽略**（安装作用域由本机 `teamai init --scope` 决定） |
| `reviewers` / `packages.npm` | `string[]` / `[{name, version}]` | 团队评审者与 npm 包依赖 |
| `sharing.rules.enforced` / `recall.enabled` / `docs.localDir` / `env.injectShellProfile` / `coAuthor.enabled` / `autoCompact.tokens` / `gitExclude.enabled` / `contributeHint.enabled` / `intervention.correctionKeywords` | 各对应类型 | 团队级基线键；`docs.localDir` 默认 `~/.teamai/docs`；`gitExclude.enabled` 新建团队默认写 `true` |
| `sharing.webhooks.{enabled, endpoints}` | `{url, type, events, secret, timeout, retries}` | `type` 取 `json` / `feishu` / `wecom`；`events` 含 `session-start`/`session-stop`/`skill-use`/`push`/`pull`/`*`；`secret` 附 `X-TeamAI-Signature`；默认 `timeout: 5000` ms、`retries: 3`；**永不发送工具参数或输出**；用 `teamai webhook list/test [--dry-run]` 调试 |
| `toolPaths.<tool>` | 对象 | 调整非 Claude/Codex 工具路径 |
| `workflows.retention` | 时长（如 `14d`）/ `never` | `doctor --fix` 清理已结束运行残留的保留期限 |
| `workflows.driver` | `local` / `none` / `<name>` | `score`、`benchmark run`、`score --drain` 与会话启动运行读取（`workflow start`/`resume` **不读取**） |

#### B. 本地成员设置（`config.yaml` 5 级解析与 `ai.tool`）
- **14 项成员设置全集**：`ai.tool`、`workflows.*`、`recallEnabled`、`contributeHintEnabled`、`mrHintEnabled`、`coAuthorEnabled`、`usageReportEnabled`、`codexTrustEnabled`、`modelAliases`、`sessions`、`scoring`、`autoCompactTokens`（`0` 表示退出团队自动压缩）、`updatePolicy`（`auto`/`prompt`/`skip`）、`updateOtherInstallations`（默认 `false`）。
- **`ai.tool` 解析顺序**：① `TEAMAI_AI_TOOL` → ② 工作区 `config.yaml` `ai.tool` → ③ `~/.teamai/config.yaml` `ai.tool`（安装外命令仅读此层）→ ④ 首个可启动已安装工具（Claude Code 及内部版 → Codex 及内部版 → `tool-support` 标明支持 AI 调用的其他工具）。`ai.tool` 指向不可运行工具或工作区配置无法解析时，AI 调用失败并精确指明文件路径与键名。
- **`workflows.allow` 硬锁死**：`~/.teamai/config.yaml` 中的其他键类型错误仅告警跳过并下穿，**唯独 `workflows.allow` 含非法值或文件不可读会阻断全部工作流命令直至修复**。
- **`toolRoots`（`init` 写入）**：记录 `claude`、`codex`、`cursor-data`、`cursor-config`；位于主目录或 `~/.config/` 之外的根目录**仅用于读取会话**、不投递资产；清除变量重初始化（如 `CLAUDE_CONFIG_DIR= teamai init`）。

---

### 2. 自定义工具实例（`tools/`）与模型目录切换

- **`tools/<name>.yaml`（或 `TOOL.yaml` / `tools/<ns>/<name>.yaml`）**：
  - `schemaVersion: v1alpha1`、`name`、`extends`（**仅支持 `claude` 或 `codex`**，否则报非法）、`command`（`PATH` 上单一可执行名，禁路径/空格/参数/`:`/`*`/`?`）、`home: { dir, env }`、`paths`。
  - **严格禁令**：`home.env` 不可为 `CLAUDE_CONFIG_DIR` 或 `CODEX_HOME`；覆盖内置 `tools/<tool>.yaml` 禁设 `command`/`home`；实例主目录不可与他工具冲突或直接为 `$HOME`；解析实例主目录时忽略 `XDG_CONFIG_HOME`/`XDG_DATA_HOME` 一律按 `~/<dir>` 解析；两命名空间重名时均不生效。
  - 个人覆盖可放 `~/.teamai/tools/<name>.yaml`（无需信任，但 `workflow resume --next` 不读）；团队实例需信任（记录于 `~/.teamai/trust/tools.json`），无人值守运行未信任实例报 `tool_not_accepted`。
  - 内置 `tools/claude.yaml` 覆盖 `paths` 时会整块替换默认条目，若漏掉 `settings` 键将导致 Hook 对齐静默跳过该工具（`teamai doctor` 告警）。
- **模型配置切换与个人目录**：
  - `models/models.yaml` 硬校验 `api_key` 须为字面 `${API_KEY}` 且 `base_url` **不能以 `/v1` 结尾**。
  - CLI：`teamai models list`、`teamai models switch [<id>] [--agent] [--model] [--dry-run]`、`teamai models configure <id> (--from-env <VAR> | --api-key-stdin)`、`teamai models add <id> --name ... --protocol ... --base-url ... --model ... --from-env ...`、`teamai models restore [--agent]`、`teamai models remove local:<id>`（个人配置存入 `~/.teamai/models/models.yaml` 且 `local:` ID 不可与团队冲突）。
  - Muse Code 凭据写入 `~/.teamai/models/env.sh`（`META_API_KEY`）；Antigravity CLI（`agy`）写入 `~/.teamai/models/agy-env.sh`（封装 `agy()` 局部设置 `GEMINI_API_KEY`/`GOOGLE_GEMINI_BASE_URL`，不污染 `gemini` CLI）；人工编辑过的 agent 配置文件会被 `models switch`/`restore` 跳过。

---

### 3. 全量环境变量与本地目录契约

- **TeamAI 控制变量**：`TEAMAI_AI_TOOL`、`TEAMAI_RECALL_DISABLED`、`TEAMAI_MODE`（`unattended`）。
- **工具主目录 / Profile 变量**（首次 `pull` 或 `init` 记入 `~/.teamai/tool-homes.json`）：
  - `CLAUDE_CONFIG_DIR`、`CODEX_HOME`、`CURSOR_DATA_DIR`、`CURSOR_CONFIG_DIR`
  - `XDG_CONFIG_HOME` / `XDG_DATA_HOME`、`OPENCODE_CONFIG_DIR`
  - `HERMES_HOME`、`HERMES_DATA_DIR_SUFFIX`（Windows 用 `%LOCALAPPDATA%\hermes`，动态读 `active_profile`）
  - `PI_CODING_AGENT_DIR`、`OMP_PROFILE`、`PI_PROFILE`、`PI_CONFIG_DIR`
  - `CODEBUDDY_CONFIG_DIR`、`COPILOT_HOME`、`DSH_HOME`、`JOYCODE_HOME`
  - `OPENCLAW_STATE_DIR`、`OPENCLAW_HOME`、`OPENCLAW_PROFILE`
  - 自定义实例 `home.env`
- **本机核心状态文件**：`~/.teamai/config.yaml`、`~/.teamai/projects/<slug>/config.yaml`、`~/.teamai/tool-homes.json`、`~/.teamai/trust/tools.json`、`~/.teamai/tools/`、`~/.teamai/models/{models.yaml,env.sh,agy-env.sh}`、`~/.zcode/cli/config.json`（`hooks.maxOutputBytes` 默认 `32768`，`doctor` 计算下界校验）、`~/.kiro/hooks/{teamai.json,teamai-team.json}`（`pull` 清理旧 `agentSpawn`，Kiro 2.x 不加载 `teamai.json`）。[^teamai-reference]

---

## 关联知识节点

- 核心概念与分发：[分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md) · [Sharing 指南精编译](teamai-guide-sharing-digest.md)
- 量化与运维：[Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [Scorers 指南精编译](teamai-guide-scorers-digest.md) · [Dashboard 指南精编译](teamai-guide-dashboard-digest.md) · [Reporting 指南精编译](teamai-guide-reporting-digest.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)

[^teamai-reference]: TeamAI Reference Guide (`raw/teamai-guide-reference.md`).
