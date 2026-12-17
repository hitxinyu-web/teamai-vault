---
title: "Dashboard 指南精编译（多页签视图、API、资源分层与会话同步迁移）"
type: source-summary
description: "raw/teamai-guide-dashboard.md（558 行）逐行精编译：3 组侧栏页面与隐私红线、3 个 JSON API、requests.jsonl 13 字段 Schema、资源分层 8 状态、Session 13+ 平台同步迁移与 10 秒锁回滚机制。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/measurement
  - architecture/observability
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "e86f7ab4dc191e4365efe862f309f6f7847b4a4581faf013420b6b0633d0cec4"
sources:
  - id: teamai-dashboard
    resource: "/raw/teamai-guide-dashboard.md"
    title: "TeamAI Dashboard Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T03:15:00Z" }
aliases:
  - "TeamAI Dashboard Guide Digest"
  - "Session Sync & Migration"
x-kc-extends:
  - "/wiki/sources/teamai-measurement-guides-summary.md"
x-kc-corroborates:
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
  - "/wiki/patterns/lock-uninstall-and-troubleshooting.md"
---

# 📥 Dashboard 指南精编译（多页签视图、API、资源分层与会话同步迁移）

## TL;DR
- **信息架构、端口与页面隐私红线**：`teamai dashboard --port <port>`（默认 `3721`）将视图分为总览 + 执行/上下文/改进 3 组，严格隔离本机 vs 团队数据（`<1100 px` 切卡片）；所有页面恪守不展示提示词正文、diff、转录、评审理由、MCP 密钥值与本地路径的隐私边界，且浏览器 HITL 审批在 Agent 会话启动时禁止操作（`Origin` 检查防跨站但不能防本机脚本伪造 `Origin`）。[^teamai-dashboard]
- **多页签观测与跨面板口径陷阱**：`Token 与费用` 使用 **UTC** 窗口（团队视图**仅含 Prompt tokens，不含 output**），`工作流运行` 本地评分健康按**本地日期**计 `daily_limit` 并排除失败评审，`改进中心` 团队技能采纳固定 **30 天**且次数为**全时累计**（macOS/Linux 后台 prompt hook 竞态可能漏计首轮 skill）；`基准测试` 按 7 元组身份追踪，校准置信区间严格高于 0 时自动置顶告警。[^teamai-dashboard]
- **HTTP JSON API 与 `requests.jsonl` 精确契约**：提供 `/api/tokens?days=`、`/api/tokens/team?days=&workspace=` 与 `/api/workspaces` 三个接口；本地 `~/.teamai/dashboard/requests.jsonl`（保留 90 天）每行包含 13 个精确字段，配合 LiteLLM 价格表与 `modelAliases` 实现下次 Stop 回溯计价（10 个直采工具中 `agy` 因缺模型名显示“仅 token”）。[^teamai-dashboard]
- **Session 同步/迁移全套命令与并发锁**：支持 13+ 平台与 Hermes 跨工具迁移及 `session save`/`push`/`pull`/`rollback`；所有 teamai 推送与 `--scrub` 自动按 8 类路径规则脱敏并重命名含路径的旧标题；写入 `teamai-reports` 受跨命令互斥检测与 **10 秒本地串行锁**保护，失败触发事务回滚并保留备份路径。[^teamai-dashboard]

---

## 核心条款与要点

### 1. 启动参数、侧栏信息架构与页面隐私边界

- **启动与响应式**：`teamai dashboard [--port <port>]`（默认 `http://localhost:3721`）；窗口窄于 `1100 px` 时，`资源` 与 `资源分层` 表格切换为卡片布局。[^teamai-dashboard]
- **3 组侧栏与数据归属**：
  - **总览**：`会话共享`、`成员设置`、`会话产出`（30 天）及资源问题告警横幅。
  - **执行**：`会话`、`Token 与费用`（本机/团队）、`工作流运行`、`评分器`、`基准测试`、`分发`。
  - **上下文**：`知识库`（`/kb-report`，团队仓库）、`资源` & `资源分层`。
  - **改进**：`改进中心`（团队仓库）、`自我改进`。
- **6 项页面级隐私红线**：`会话共享` 仅示计数与配置名；`工作流运行` 不向团队/页面暴露输入、`for_each` 项、输出、提示词、HITL 消息或本地路径；`评分器` 不读不示推理、转录、diff 或原始会话 ID；`基准测试` 不示提示词/diff/转录；`资源` 不示正文及 MCP 环境变量值；`会话产出` 的 commit/PR ID 与链接仅留本机。[^teamai-dashboard]

---

### 2. 总览面板、改进中心、工作流运行、评分器与自改进视图

- **总览三大面板**：
  - `会话共享`：展示各模式发布/评分策略来源、`ask` 语义区别（有人值守=摩擦提醒提议；无人值守=等同 `off`）、5 类本地队列计数（`活跃`/`等待 drain`/`保留在本机`/`等待归档`/`已归档`）、对应模式 `score --drain` 命令（非无人值守 shell 用 `TEAMAI_MODE=unattended teamai score --drain`）与未读启用工具提醒。
  - `成员设置`：对照工作区（`~/.teamai/projects/<slug>/config.yaml`）、本机（`~/.teamai/config.yaml`）、User Scope 与团队配置的 6 个键（`ai.tool`、`workflows.tools.default`、`recallEnabled`、`updatePolicy`、`workflows.retention`、`autoCompactTokens`），标出 `未使用`（被 User Scope 占权或格式无效如 `"2 weeks"`）及未读取成员键（如无用户安装时的 `excludedSkills`）。
  - `会话产出`：归因滞后提示——`teamai contribute` 记入的 learning 即刻可见，而 commit/PR 须等会话空闲达到 `6h`（`idle`）归档后才移入该面板。[^teamai-dashboard]
- **改进中心（7/30/90 天）**：数据新鲜度受最近成员 `push` 限制；含 4 张每日图（会话含/无纠偏、已知费用含日均、轮次、活跃成员）；上一等长时段会话过少时不显示变化；**页面完全只读**，每条建议与知识维护项直接给出可执行 CLI 命令。**团队技能采纳**固定展示 **30 天**，按“使用人数 desc → 最近使用 desc”排序；**影子技能** = 多人仍在用但已不在团队仓库中的技能；次数为**全时累计**非窗口统计。**macOS/Linux Hook 竞态**：未原生携带 turn ID 的工具（Claude Code/Codex/Cursor/CodeBuddy/Muse 之外）在后台异步跑 prompt hook，若首轮工具调用快于 hook 落盘会误归上一轮并在重复时静默丢弃计数。[^teamai-dashboard]
- **工作流运行与浏览器 HITL**：
  - 展示实时本地运行（隐藏 `private` 运行）、团队历史与交接运行（`--claim`/`--next`/原机认领，缺项提示 `运行器需要`/`其机器需要`/`本机缺少`）、分支保留状态及清理命令 `teamai doctor --fix`、缺密钥指引 `teamai env add/set`。
  - **7 种 Pass 评分器状态**：`尚未评审`、`未被抽样`、`评审中`、`等待 CI`（不计中断）、`已中断 3/4 · 到期 <time>`（4 次/14 天，预判阶段不计中断）、`已失败 · <code>`（可用 `teamai score --run ... --step ... --pass ... --scorer ...` 重开）、`已过期`（14 天）。
  - **本地评分健康**：7 天标签/token（含 benchmark 标签，**排除失败评审**）、缺失标签列表（最多 25 条）、按**本机日期**统计每日会话评审数对比 `daily_limit`。
  - **浏览器审批安全边界**：Agent 会话内启动 Dashboard 记 `agent: true` 并**禁止批准必需审批**；后端校验 `Origin` 头拒收跨站与无头 `curl`，但**文档明示这只能证明来自浏览器、无法阻止本机脚本伪造 `Origin`**。[^teamai-dashboard]
- **评分器页 & 自我改进页**：
  - `评分器` 按 5 轴隔离单指标（默认优先模型评判且选带 `teamRevision` 的最新 rubric），支持 7/30/90/180 天、**9 个 Group-by 维度**（含按技能多选复计）、`git merge-base --is-ancestor` 团队 commit 拆分、最多 1,000 条失败标签、**首次失败定位器**（严格全过→全挂且修订不相交）、30 天摩擦提醒状态与 Judge-Human 一致率。
  - `自我改进` 展示 6 阶段漏斗、180 天 `Landed`/`Closed` 与 GitHub/GitLab/TGit/GitCode PR 合并率（支持 squash/rebase head 保留）、30 天不合格原因（`uncommitted changes`、`start not recorded`、`commit not in this checkout`）、CI 配置检查与最近 10 次运行。[^teamai-dashboard]
- **基准测试页（30/90/365 天）**：
  - 合并本机与 `teamai-reports`（同名以本机为准）；通过率 = `passed / planned`（基线无效任务计未通过）；`当前` 版本仅认跑全任务与全 arm 的最新运行（`--task`/`--arm` 部分跑不顶替）；arm 按 7 元组 `(name, tool, model, effort, team, workflow, role)` 区分；单 arm 用 **95% Wilson CI**，对比页签配对差值用 **95% Newcombe CI**；Pareto 标 `占优`/`互不占优`/`无法区分`；折线标 `团队资源已改动 · <sha>`、`工具已更新 · <tool> <ver>`、`套件已改动`；**校准 95% CI 严格 > 0 时自动置顶告警**；换评判器配对自动排除并标明具体新旧评判器；带角色 arm 关联生产评分器并附 95% Wilson CI（交叉则标 `无法区分`）。[^teamai-dashboard]

---

### 3. 资源分层、Token/费用与 HTTP JSON API

- **资源与资源分层**：展示三层覆盖与 **8 种状态**（`生效`、`已被替换`、`此处未启用`、`未订阅`、`已关闭`、`无效`、`已拒绝`、`本次 pull 暂缓`）；校验工作流目录 `<= 1 MB`、按 `language` 选 `RULE.md`/`RULE.zh.md`、工具 `${TEAMAI_RULE_DIR}`、`rules/teamai-recall/` 必含 `"Nothing was searched:"`，以及 5 个内置默认 hook 提示词差异。[^teamai-dashboard]
- **Token 与费用（UTC 窗口）与 10 工具直采**：
  - 覆盖 **Claude Code、Codex、CodeBuddy、WorkBuddy、Copilot CLI、OpenCode、Pi、Oh My Pi、Muse Code、agy** 共 10 款工具在会话停止时直采本地日志（`agy` 不报模型名显示 `仅 token`）。
  - 使用随发版内置的 **LiteLLM** 价格表（计入长提示词、fast mode、Codex flex、1 小时缓存写入；Pi/OpenCode 工具直报费用原样采用）；**历史费用一经写入永久冻结**，不因后续目录更新改写。
  - `modelAliases` 在 `~/.teamai/config.yaml` 或工作区配置中映射企业网关别名后，会话**下次 Stop 时自动回溯计价**此前未定价值的请求。
- **`~/.teamai/dashboard/requests.jsonl`（保留 90 天）13 字段精确 Schema**：
  `id`、`timestamp`（UTC ISO-8601）、`tool`、`sessionId`、`model`、`inputTokens`、`outputTokens`、`cacheReadTokens`、`cacheCreationTokens`、`costMicros`（微美元整数）、`costSource`（如 `"catalog"`）、`priceVersion`（如 `"litellm-2026-10-31-b264711"`）、`cacheSavingsMicros`。[^teamai-dashboard]
- **3 个 HTTP JSON API 端点**：
  - `GET /api/tokens?days=<7|30|90>`（含 `.byModel[]` 的 `.model` 与 `.pricedRequests`）
  - `GET /api/workspaces`（获取工作区 `<id>`）
  - `GET /api/tokens/team?days=<7|30|90>&workspace=<id>`（读取本地已拉取 `stats/<member>.yaml`；窗口视图**仅显示 Prompt tokens 不含 output**，`All-time tokens` 才含 output；排除未上报/未 `pull` 成员并列出；HTTP 仓库与“未归类会话”工作区无团队汇总）。[^teamai-dashboard]
- **人工干预细节**：默认关键词含 `不对 / 重来 / wrong`；`sharing.intervention.correctionKeywords` 仅对**下次 `teamai pull` 后的新输入**生效且只传计数；**Cursor Stop-hook** 读取中断事件并排除配额/模型错误，重复触发不重复计数。[^teamai-dashboard]

---

### 4. Session Save、Session 同步/迁移与 10 秒并发锁

- **`teamai session save [--session-id <id>] [--push] [--force]`**：写入脱敏摘要到 `~/.teamai/session-logs/<年-月>.md`；默认仅当存在人工干预或使用 **`>= 3` 个工具** 时 `--push` 上传（`--force` 强制）。[^teamai-dashboard]
- **13+ 平台与 `teamai session` 全套 CLI**：支持 `claude-code`、`codex`、`qoder`、`qoder-cn`、`codebuddy`、`codebuddy-ide`、`cursor`、`workbuddy`、`opencode`（CLI `>= 2.0`）、`pi`、`omp`（只读）、`copilot`（只读）、`agy`（CLI 与 2.0 只读，需 `sqlite3`；IDE 除外）及 `hermes`（SQLite，需 `sqlite3`）。包含子命令 `platforms`、`migrate <id> -s <src> -t <dst> [--all] [--limit] [--json] [--push] [-y] [--scrub] [--dry-run]`、`rollback <id> --platform <tool> [--cwd]`、`push`、`pull`、`list [--all] [--finished] [--within 3d] [--suite] [--json]`、`show`、`search`、`resume` 及 `--repo-root <path>`。
  - **OS 与兼容性陷阱**：**Windows 下拒绝迁入或恢复 `cursor` / `workbuddy`**（需 `sqlite3` 注册）；CodeBuddy/WorkBuddy 超 255 UTF-8 字节路径按 `180B 前缀 + 哈希` 截断；**v0.28.0 分水岭**（`<= 0.28.0` 仅读旧默认分支归档，须全员升级才能读 `teamai-reports`）；不覆盖已迁移会话（须先 `session rollback`）。
  - **`--json` 规范与错误码**：单行 `{ "data": ... }` / `{ "error": { "code", "message" } }`（错误码 `no_adapter`、`tool_unavailable`、`not_found`、`unreadable`、`prompt_refused`、`session_not_found`）。[^teamai-dashboard]
- **8 类路径脱敏改写与 `meta.json` / `_index.json`**：
  - 仓库文件 `<HOME>/app/src/a.ts` → `<repo>/src/a.ts`；主目录 `<HOME>/.claude/...` → `~/...`；临时目录 → `<tmp>/<project>/...`；Windows `<WIN_HOME>\app\...` → `<repo>\...`；Git Bash `/c/.../app/...` → `<repo>/...`；`file://` URI → `file://<repo>/...`；非仓库目录 → `<cwd>/...`；保留相对路径、URL 路径与 HTTP URL。同步改写标题、正文、思考、工具调用/结果与密钥，并在下次 `--scrub` 推送时重命名含路径的旧标题。归档至 `teamai-reports` `sessions/repos/<repo>/<author>/`。
  - `meta.json` 含 `origin`（`platform`/`author`/`cwd`/`repoIdentity`）与 `agent`（`v`/`tool`/`model`/`team.{revision,localChanges,selection.primaryRole}`/`project.{commit,dirty}`/`teamai`/`driver`/`fingerprint`）；采集不一致、无捕获、步骤工作区或 `migrate --push` 时省略 `agent`，会话内 `pull` 切了修订时省略 `agent.team`。`_index.json` 额外记录 `teamRevision` 供 `git show` 审计。[^teamai-dashboard]
- **并发互斥与 10 秒串行锁**：`session push`、`session migrate --push` 与 `session pull` 跨命令冲突直接以 `1` 退出并报 `Error: Another teamai command is writing teamai-reports`；同命令并发等待 **10 秒**串行锁；写归档失败自动事务回滚（若回滚也失败则保留备份路径供手动恢复）。[^teamai-dashboard]

---

## 关联知识节点

- 导览总纲：[Benchmark、Dashboard、用量上报与评分器指南摘要](teamai-measurement-guides-summary.md)
- 姊妹精编译：[Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [Scorers 指南精编译](teamai-guide-scorers-digest.md) · [Reporting 指南精编译](teamai-guide-reporting-digest.md)
- 综合与排坑：[TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)

[^teamai-dashboard]: TeamAI Dashboard Guide (`raw/teamai-guide-dashboard.md`).
