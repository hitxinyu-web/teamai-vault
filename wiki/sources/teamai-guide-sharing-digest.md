---
title: "Sharing 指南精编译（模型别名、会话发布策略、凭据与共享资产契约）"
type: source-summary
description: "raw/teamai-guide-sharing.md（848 行）逐行精编译：Skills/Rules/Agents/Docs 共享与合并校验、models/aliases.yaml 与 models.yaml、sessions.publish 策略、Env/Hooks/MCP 分发细节与全套兼容性陷阱。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/distribution
  - architecture/configuration
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "4b83e148d4d7e016c14c1a9ef1c15ab5e3c3359bfdf4430608b9c03630e5debc"
sources:
  - id: teamai-sharing
    resource: "/raw/teamai-guide-sharing.md"
    title: "TeamAI Sharing Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:05:00Z" }
aliases:
  - "TeamAI Sharing Guide Digest"
  - "models/aliases.yaml Schema"
x-kc-extends:
  - "/wiki/concepts/layered-distribution-and-scopes.md"
x-kc-corroborates:
  - "/wiki/sources/teamai-guide-scorers-digest.md"
  - "/wiki/sources/teamai-guide-dashboard-digest.md"
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
---

# 📥 Sharing 指南精编译（模型别名、会话发布策略、凭据与共享资产契约）

## TL;DR
- **模型别名（`models/aliases.yaml`）与网关配置（`models/models.yaml`）**：别名须匹配 `[a-z][a-z0-9-]*`，支持按工具映射字符串或 `{ model, effort }` 对象（Trae 项目级不写 `model`、Antigravity 仅写已映射别名）；`models/models.yaml` 定义网关 `profiles` 与 `api_key: ${API_KEY}`（密钥留本机），通过 `teamai models switch <id>` 切换。[^teamai-sharing]
- **会话发布策略（`teamai.yaml` `sessions.publish`）**：默认 `{ attended: ask, unattended: auto }`（无人值守自动通过 `teamai score --drain` 脱敏归档到 `teamai-reports`；`unattended: ask` 等同 `off`）；成员 `config.yaml` 按模式逐项覆盖；HTTP 团队仓等同 `off`；`review --branch` 拒收非法模式值。[^teamai-sharing]
- **目录化共享资产（Skills / Rules / Agents / Hooks / MCP）与校验门禁**：统一使用 `${TEAMAI_RULE_DIR}` / `${TEAMAI_AGENT_DIR}` / `${TEAMAI_HOOK_DIR}` / `${TEAMAI_MCP_DIR}` 注入版本化哈希路径；同名文件与目录冲突时 `pull` 拒发（或保留旧装），`review --branch` 失败；12 个保留目录标记文件名（`WORKFLOW.yaml`、`RULE.md`、`AGENT.md`、`HOOK.yaml`、`MCP.yaml`、`SCORER.md`、`SUITE.yaml`、`SKILL.md` 等）严格区分大小写，旧版 CLI 遇到会跳过并提示升级。[^teamai-sharing]
- **Env 按目录自动切换、Hooks 分发与默认 Hook 覆写**：`bash`/`zsh` 自动按进入目录切换项目/工作区环境变量（冲突值保持现状，禁用 `BASH_ENV`/`HOME`/`IFS`/`PROMPT_COMMAND`/`__TEAMAI_*`）；`sharing.hooks.requireTeamScripts: true` 仅保留使用 `${TEAMAI_HOOK_DIR}` 或 `~/.teamai/team-scripts/` 的目录 Hook；5 个内置默认 Hook 仅限仓库根目录覆写且 `<text>.md` 基础文件必填。[^teamai-sharing]

---

## 核心条款与要点

### 1. 模型别名、`models.yaml` 与 `sessions.publish`

- **`models/aliases.yaml`（或 `models/<ns>/aliases.yaml`）**：
  - 键名须符合 `[a-z][a-z0-9-]*`，将别名映射至各工具的 string（如 `claude: haiku`）或 `{ model: opus, effort: high }`。
  - **工具特殊约束**：Trae / Trae CN 项目 `.trae/agents` 永不写入 `model`（Trae CN 用户级可写别名或 `tool_extras.trae-cn`）；Antigravity（`agy`）忽略未识别模型，复制时只写已映射给 `agy` 的别名模型。[^teamai-sharing]
- **`models/models.yaml`（或 `models/<ns>/models.yaml`）**：定义 `profiles[]`（`id`、`name`、`base_url`、`api_key` 支持 `${API_KEY}`、`model_groups: [{ protocols, models }]`），经 `teamai models switch <profile-id>` 切换，密钥永不入 Git。[^teamai-sharing]
- **`teamai.yaml` `sessions.publish`**：合法值为 `off`、`ask`、`auto`，默认 **`{ attended: ask, unattended: auto }`**。`attended: ask` 在摩擦提醒调用 `teamai-share-learnings` 时询问一次（`--confirmed` 可由 Agent 代答）；`attended: auto` 在空闲达 `idle`（默认 6h）后由 `teamai-finished-sessions` 自动归档。成员 `config.yaml` 按模式独立覆盖，未写模式回退 `teamai.yaml`。[^teamai-sharing]

---

### 2. Skills、Rules、Agents、Docs 与保留标记文件名

| 资产目录 | 文件 / 目录契约与路径替换 | 冲突、特殊工具规则与 `push` 边界 |
| :--- | :--- | :--- |
| **`skills/`** | `skills/<name>/SKILL.md` 或单文件 `skills/<name>.md`（无 `description` 的 `.md` 当普通笔记忽略） | 同名 `.md` 与目录共存时 `pull` 都不发、`review --branch` 失败；单文件投递后在工具侧新增的伴生文件不会随 `push` 回传；`self` 模式落后主干推改会覆盖主干文件时以退出码 **`2`** 拒绝 |
| **`rules/`** | `rules/<name>/RULE.md`（支持 `RULE.zh.md`/`RULE.en.md`，语言文件 frontmatter 被忽略）+ `${TEAMAI_RULE_DIR}` | `sharing.rules.enforced` 禁止成员删规则；`agy` 自动将 `paths:` 转为 `trigger: model_decision`（无则 `always_on`）；`related:` 限 `MAPS_TO`/`REFERENCES`/`SUPERSEDES`/`CONFLICTS_WITH`（跨出列表导致 `review --branch` 失败）；`rules/teamai-recall/` 仅放修改文件，须保留必需行且禁含链接 |
| **`agents/`** | `agents/<name>.yaml` 或 `agents/<name>/AGENT.md`（`${TEAMAI_AGENT_DIR}`） | 目录型 agent **仅下发给 Markdown-agent 工具**（Claude/CodeBuddy/JoyCode/Oh My Pi，不发 Codex）；`agy` 映射工具名并独占 `.agents/agents`；`agents/teamai-recall.yaml` 替换内置 recall agent 时须调 `teamai recall --caller teamai-recall`；`self` 模式遇远端已改停止并提示 `push --carried <path>@<blob>` |
| **`docs/`** | 同步至 `sharing.docs.localDir` | `status`/`push` 探测现有文档修改，匹配历史/当前版本视作副本跳过；新文档须在团队仓新增 |
| **保留标记文件名** | `WORKFLOW.yaml`、`HOOK.yaml`、`RULE.md`、`MCP.yaml`、`SUITE.yaml`、`SCORER.md`、`AGENT.md`、`DRIVER.yaml`、`RUNTIME.yaml`、`SANDBOX.yaml`、`TOOL.yaml`、`SKILL.md` | **严格大小写敏感**：目录下出现 `AGENT.md` 或 `RULE.md` 会将整目录（含命名空间目录！）收编为单个目录资产并清理旧独立文件；旧版 CLI 遇到未知标记会跳过并提示 `teamai update` |

---

### 3. Env（按目录 Shell 加载）、Hooks 与 MCP Server 分发细则

- **`env/` 与 `secrets.yaml`**：
  - `env/env.yaml`（`variables`）与 `env/secrets.yaml`（`secrets`，密钥值由 `teamai env set <KEY>` 存本机并用 `teamai env exec --` 执行）；`env/<ns>/env.yaml` 覆盖根目录同名键。
  - **按目录 Shell 加载（仅 `bash` / `zsh`）**：`pull` 注入启动脚本在 `cd` 时切换变量并在退出时恢复个人值；工作区含已初始化仓库时加载工作区+仓库变量（冲突值**保持原值并提示**）；仅设 `inheritUserScope: true` 时继承用户层非密钥变量（**永不继承 user scope 密钥**）；可用 `injectShellProfile: false` 关闭；禁用变量 `BASH_ENV`、`HOME`、`IFS`、`PROMPT_COMMAND` 及 `__TEAMAI_*`。[^teamai-sharing]
- **`hooks/` 与 5 个默认 Hook 覆写**：
  - 内置安装 `SessionStart`、`PostToolUse`、`UserPromptSubmit`、`Stop`；Claude Code `>= 2.1.119`（macOS/Linux）将 `PostToolUse` 拆为异步通配 + 同步 `TodoWrite`；Codex `>= 0.148.0` 仅 `UserPromptSubmit` 同步调 `~/.teamai/bin/teamai`；本地全禁 `TEAMAI_HOOKS_DISABLED=1`。
  - 目录 Hook（`hooks/<id>/HOOK.yaml`，禁止子模块或嵌套 `.git`）投递至 `<id>.<8-hex-hash>`；root `hooks/hooks.yaml` 支持 `builtin: { disabled, overrides }`；`sharing.hooks.autoApply: false` 须手动 `teamai hooks inject`；`sharing.hooks.requireTeamScripts: true` 仅保留使用 `${TEAMAI_HOOK_DIR}` 或 `~/.teamai/team-scripts/` 的命令。
  - 非原生 Hook 工具（OpenCode `>=2.0` 风格、Pi/OMP [PreToolUse 限 25s]、OpenClaw [`plugins.allow` + JSON5 不自动改]、Kiro、Hermes [300s]、Antigravity [`~/.gemini/config/hooks.json`]）由 teamai 经标准 Claude stdin JSON 代理执行（`PreToolUse` 退出码 `2` + `stderr` 阻断）。
  - **5 个默认 Hook 覆写**（仅限仓根，不可放命名空间）：`teamai-friction-reminder`、`teamai-mr-hint`、`teamai-todowrite-hint`、`teamai-env-hint`、`teamai-package-hint`（禁写 `command`，含语言文件时基础 `<text>.md` 必填）。[^teamai-sharing]
- **`mcp/`**：
  - 目录 MCP（`mcp/<name>/MCP.yaml`）**仅限 `transport: stdio`**（`${TEAMAI_MCP_DIR}`，投递至 `<name>.<8-hex-hash>`）；`sharing.mcp.allowedCommands` 校验启动命令；`http`/`sse` 留在 `mcp.yaml`。
  - 注释敏感策略：JSONC 工具（OpenCode/Cursor/CodeBuddy/Qoder/Pi）保留注释，严格 JSON 工具（Claude/Codex/Muse）遇注释告警跳过；Codex TOML 若行内表 `[mcp_servers]` 修改后不合法则中止；WorkBuddy 按 `last-launch.json` 切换 `.workbuddy` / `.workbuddy-ai`（配 `sharing.gitExclude` 写 `.codebuddy.json`）；`agy` 跳过 `sse` 仅支持 `stdio`/`http` 并写入 `.agents/plugins/teamai/`；`mcp inject`/`remove` 或 `uninstall` 遇工具配置解析错误以退出码 **`1`** 退出并保留配置待重试。[^teamai-sharing]

---

## 关联知识节点

- 核心概念：[分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md)
- 配置与运维：[Reference 配置参考精编译](teamai-guide-reference-digest.md) · [多工具投递路径与 Hook 等待边界](../patterns/multi-tool-delivery-and-hook-boundaries.md)
- 量化与隐私：[Scorers 指南精编译](teamai-guide-scorers-digest.md) · [Dashboard 指南精编译](teamai-guide-dashboard-digest.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)

[^teamai-sharing]: TeamAI Sharing Guide (`raw/teamai-guide-sharing.md`).
