---
title: "TeamAI 权限治理与安全边界"
type: synthesis
description: "系统梳理 teamai-cli v0.22.0 的五层权限治理与安全隔离模型：Git 委托授权、角色分发上限、工作流 invoke 控制、运行时凭据/只读隔离与本机作用域边界。"
created: "2026-12-16"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/security
  - architecture/governance
  - architecture/synthesis
  - depth/l2-operations
  - diataxis/explanation
status: stable
sources:
  - id: teamai-distribution
    resource: "/raw/teamai-guide-distribution.md"
    title: "TeamAI Distribution Guide (zh-CN)"
  - id: teamai-runtime-protocol
    resource: "/raw/teamai-guide-runtime-protocol.md"
    title: "TeamAI Step Runtime Protocol Guide (zh-CN)"
  - id: teamai-scorers
    resource: "/raw/teamai-guide-scorers.md"
    title: "TeamAI Scorers Guide (zh-CN)"
  - id: teamai-benchmarks
    resource: "/raw/teamai-guide-benchmarks.md"
    title: "TeamAI Benchmarks Guide (zh-CN)"
  - id: teamai-workflows-readme
    resource: "/raw/teamai-workflows-README.md"
    title: "Default Workflows README (zh-CN)"
  - id: teamai-scorers-readme
    resource: "/raw/teamai-scorers-README.md"
    title: "Default Scorers README (zh-CN)"
  - id: teamai-self-improvement
    resource: "/raw/teamai-guide-self-improvement.md"
    title: "TeamAI Self-Improvement Guide (zh-CN)"
  - id: teamai-tool-support
    resource: "/raw/teamai-guide-tool-support.md"
    title: "TeamAI Tool Support Matrix (zh-CN)"
  - id: teamai-faq
    resource: "/raw/teamai-guide-faq.md"
    title: "TeamAI FAQ & Uninstall (zh-CN)"
  - id: teamai-dashboard
    resource: "/raw/teamai-guide-dashboard.md"
    title: "TeamAI Dashboard Guide (zh-CN)"
  - id: teamai-readme
    resource: "/raw/teamai-README.zh-CN.md"
    title: "TeamAI CLI README (zh-CN)"
  - id: design-team-intelligence
    resource: "/raw/teamai-design-team-intelligence-platform.md"
    title: "Team Intelligence Platform Design"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T03:15:00Z" }
aliases:
  - "TeamAI Permissions & Security Boundaries"
x-kc-extends:
  - "/wiki/concepts/layered-distribution-and-scopes.md"
  - "/wiki/concepts/step-runtime-protocol.md"
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
x-kc-complements:
  - "/wiki/synthesis/teamai-architecture-synthesis.md"
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
  - "/wiki/patterns/lock-uninstall-and-troubleshooting.md"
---

# 🔐 TeamAI 权限治理与安全边界

## TL;DR
- **不自建 RBAC，委托 Git 平台治理**：`teamai-cli` 自身不维护任何权限名单或认证系统，主干保护、PR 评审与 `manifest/` CODEOWNERS 均直接沿用团队既有的 Git 托管平台权限体系。[^teamai-distribution][^teamai-readme]
- **五层正交控制模型**：权限与隔离体系由 **Git 仓库治理 → 角色分发上限 → 工作流 `invoke` 与策略单向收紧 → 运行时凭据/只读隔离 → 本机作用域边界** 共同构成。[^teamai-distribution][^teamai-runtime-protocol][^teamai-scorers]
- **清晰区分"治理约定"与"技术硬隔离"**：`manifest/members.yaml` 是经 PR 评审的团队分发边界，并非本机进程级防篡改沙箱；真正要求不越权、不泄密、只读受限的执行，必须依赖 `invoke: deny`、Step Runtime `confinedPrompt`、评分器 `isolation: verified` 与 `--sandbox` + `strict: true`。[^teamai-distribution][^teamai-runtime-protocol][^teamai-scorers][^teamai-benchmarks]
- **高危资源零隐式继承与脱敏红线**：`--inherit-user-scope` 永不继承 MCP 与密钥；凭据仅通过 Step Runtime 内存环境变量注入且禁写盘；`scores/reasoning/` 永不上报；`--team-ref` 试跑期自动禁写回推命令。[^teamai-distribution][^teamai-runtime-protocol][^teamai-scorers]

## 全景架构图（Mermaid）

```mermaid
flowchart TB
    L1["L1 · Git 平台治理层<br/>成员仅分支写权限 · 保护主干 main · manifest/ CODEOWNERS<br/>孤儿分支 teamai-reports / teamai-learnings 隔离写入"]
    L2["L2 · 角色与分发控制层<br/>manifest/members.yaml 锁定角色 (禁用 roles set)<br/>roleRequiredNamespaces · rules.enforced · namespaceMerge: intersect"]
    L3["L3 · 工作流触发与策略收紧层<br/>invoke: allow / ask / deny (防 Agent 越权代标)<br/>~/.teamai/config.yaml 只能收紧不能放开 · 提案分支目录护栏"]
    L4["L4 · 运行时凭据与隔离层<br/>init 仅传凭据名 + homeEnv 必填 + unset 扣留变量<br/>confinedPrompt 单目录只读 · 评分器 isolation: verified"]
    L5["L5 · 本机作用域与文件边界层<br/>MCP/密钥永不继承 User Scope · --team-ref 禁写<br/>pending 0600 权限 · session --scrub 脱敏 · close_failed 持锁"]

    L1 --> L2 --> L3 --> L4 --> L5
```

## 跨域对照与边界审计

### 1. 五层权限与安全控制矩阵

| 层次 | 核心机制与关键字段 | 强制力属性 | 违规或越权时的拒收行为 |
| :--- | :--- | :--- | :--- |
| **L1 Git 仓库治理** | 保护主干 + 分支 PR + `manifest/` CODEOWNERS；遥测写入孤儿分支 `teamai-reports` / `teamai-learnings`[^teamai-distribution] | **代码平台强约束** | 无主干直推权限，所有 Harness 与角色变更留痕可审；CI 发布报告缺推送权限则报待重试[^teamai-benchmarks] |
| **L2 角色分发上限** | `manifest/members.yaml`、`roleRequiredNamespaces`、`rules.enforced`、`namespaceMerge: intersect`[^teamai-distribution] | **经评审的治理边界**（非进程防篡改沙箱） | 存在 `members.yaml` 时拒绝 `teamai roles set`，Dashboard 只读；未设角色者跳过受限命名空间[^teamai-distribution] |
| **L3 工作流与策略** | `invoke: allow/ask/deny`；`scoring.yaml` 多层收敛；`self-improvement` 目录白名单[^teamai-workflows-readme][^teamai-scorers-readme][^teamai-self-improvement] | **CLI / 引擎级规则门禁** | Agent 调用 `invoke: deny` 工作流报 `invoke_denied`；本机全局配置无法开启评判；提案改越界文件报 `push_failed` 零推送[^teamai-scorers][^teamai-self-improvement] |
| **L4 运行时与凭据** | Step Runtime `credentials` 不落盘、`homeEnv`、`unset`、`confinedPrompt`、`isolation: verified`、`strict: true`[^teamai-runtime-protocol][^teamai-scorers][^teamai-benchmarks] | **技术隔离 / 协议校验** | 缺 `homeEnv` 报 `runtime_protocol` 拒启；`confined` 降级报 `confined_failed`；`best-effort` 工具不能评判 `verified` 评分器[^teamai-runtime-protocol][^teamai-scorers] |
| **L5 本机与作用域** | `--inherit-user-scope` 过滤 MCP/密钥、`--team-ref` 禁写、`grant` (`additionalDirectories`)、`0600` 锁文件、`--scrub`[^teamai-distribution][^teamai-tool-support][^design-team-intelligence] | **本机文件系统与 CLI 护栏** | `--team-ref` 固定期间禁用 `push` / `import` / `source add`；`close_failed` 持续持锁防泄露[^teamai-distribution][^teamai-runtime-protocol] |

---

### 2. 层 1–2：Git 平台委托授权与角色分发上限

- **委托代码平台管理写权限**：成员在托管平台（GitHub / GitLab / GitCode / Codeup / CNB / TGit 等）仅需分支写权限，主干保持保护；谁可以修改 `manifest/roles.yaml` 与 `manifest/members.yaml`，完全由代码平台的保护分支、PR 审批与 `manifest/` CODEOWNERS 决定，**`teamai` 自身不维护任何权限名单**。[^teamai-distribution]
- **`manifest/members.yaml` 强制分配机制**：
  - 一旦团队仓库已合并分支存在 `manifest/members.yaml`，成员执行 `teamai roles set` 会被拒绝，Dashboard 的 Distribution 页面也只展示而不可修改。[^teamai-distribution]
  - 未在文件中列出的成员持有 `default`（默认 `[]`），只接收共享资源，从而补齐"只有 `roles.yaml` 时无角色成员全量同步所有技能"的缺口。[^teamai-distribution]
  - CI 运行器同样作为成员受此约束（需按其 `git config user.name` 登记）；`teamai` 始终从已拉取的默认分支读取该文件，**成员在本机篡改或删除副本不起作用**。[^teamai-distribution]
- **精细收窄三件套（`teamai.yaml`）**：
  - `sharing.skills.roleRequiredNamespaces`：指定命名空间必须由成员有效角色的 `resources.skills` 声明后才下发；Tag 订阅不能绕过此限制。[^teamai-distribution]
  - `sharing.rules.enforced`：标记为强制规则的条目成员不可删除（常配合提示未设角色成员完成设置）。[^teamai-distribution]
  - `sharing.namespaceMerge: intersect`：默认 `union`（角色 + 项目取并集）；改为 `intersect` 后，**角色命名空间作为成员可见范围的评审上限**，当前目录激活的项目再将实际投递收窄至二者交集（`learnings` 仍保持并集以保证经验检索与贡献路由一致）。[^teamai-distribution]

```yaml
# manifest/members.yaml + teamai.yaml 组合示例
version: 1
members:
  alice: [frontend]
  ci-runner: [backend]   # 对应 CI 中 git config user.name
default: []              # 未列出成员仅接收共享资源
```

```yaml
# teamai.yaml
sharing:
  namespaceMerge: intersect
  skills:
    roleRequiredNamespaces: [ops, payments]
  rules:
    enforced: [set-your-role]
```

---

### 3. 层 3：工作流触发控制（`invoke`）与策略单向收紧

- **`invoke` 三级触发权限**：默认工作流（或团队自定义工作流）通过 `invoke` 控制是否暴露给编程 Agent 调用——`allow`（生成 skill 且在 Claude Code / CodeBuddy 预批准启动命令）、`ask`（生成 skill 但需确认）与 `deny`（不写 skill，仅允许成员在终端或父工作流启动）。[^teamai-workflows-readme]
- **防止 Agent 越权替代人类操作**：诸如 `teamai-score` 手动打标与 `teamai-benchmark` 均默认 `invoke: deny`。若在 Agent 会话中尝试执行 `teamai score --label ...`，CLI 会检测到会话环境变量并直接拒绝（`invoke_denied`），确保人工基线标签只能由本人在终端生成。[^teamai-scorers][^teamai-benchmarks]
- **策略单向收紧铁律**：
  - 两个生效命名空间的 `scorers/<ns>/scoring.yaml` 冲突时，自动取最严格值：`sessions` 按 `off` > `ask` > `auto` 收敛，`daily_limit` 取最小值，`isolation` 取更严格项。[^teamai-scorers]
  - 本机全局 `~/.teamai/config.yaml` 对所有工作区**只能关闭评判或压低 `daily_limit` 与收紧 `isolation`，永远不能替团队开启未授权的付费评判**。[^teamai-scorers][^teamai-scorers-readme]
- **自改进提案分支护栏**：`teamai self-improvement` 在 `--sandbox` 运行时，严禁修改 `pull` 管辖目录之外的文件、符号链接、无归属套件的 benchmark 文件，或破坏现有工作流/评分器契约；任一违规即以 `push_failed` 终止且**零推送**。[^teamai-self-improvement]

---

### 4. 层 4：运行时凭据隔离、`confined` 单目录只读与 `verified` 评分隔离

- **凭据不落盘与防环境变量泄漏（Step Runtime v1）**：
  - `init` 阶段仅传递凭据**名称**（不传密钥值），真实 `credentials` 随 `open`、`exec`、`prompt` 注入子进程内存环境，运行时**严禁将凭据写入磁盘或日志**。[^teamai-runtime-protocol]
  - 通过 `unset` 显式扣留敏感变量（如宿主机 `GITHUB_TOKEN`）；`init.homeEnv` 为必填字段（缺失即以 `runtime_protocol` 拒启），强制工具使用隔离主目录而非误读宿主机真实 `~/`；声明 `ownLogins` 的预登录沙箱不复制本机登录文件。[^teamai-runtime-protocol]
- **免权限提示（`full-access`）与沙箱强制**：
  - 当运行时定义或本机配置让工具以 `permissions: full-access` 运行时，`teamai` 在沙箱外会发出警告并把步骤隔离等级记为 `none`；标记为 `permissions: unattended` 的工作流步骤**强制要求** `requires: { isolation: sandbox, strict: true }`。[^teamai-runtime-protocol]
  - 若团队覆写 `teamai-benchmark` 工作流时擅自移除 `strict: true`，trial 将在**不扣留凭据**的模式下运行，且依赖工具自身权限设置而非无人值守隔离。启用 `strict: true` 时，基准 `trials` 步骤会**精确扣留 8 个敏感环境变量**：`GITHUB_TOKEN`、`GH_TOKEN`、`GITLAB_TOKEN`、`GL_TOKEN`、`CI_JOB_TOKEN`、`SSH_AUTH_SOCK`、`GIT_ASKPASS`、`SSH_ASKPASS`。[^teamai-benchmarks]
- **`confinedPrompt` 单目录只读与路径脱敏**：
  - 能够将 Agent 严格限制在单一目录读文件的运行时，在 `init` 返回 `"confinedPrompt": true` 及 `can.confined` 列表；引擎下发的 `prompt` 携带 `confined.dir`、`level` 与 `access: "read"`，运行时在 `finished` 中必须报告实际保持的级别与权限（高于声称或低于要求均触发 `confined_failed`）。[^teamai-runtime-protocol]
  - 容器挂载时应将 `dir` 映射至中性只读路径（如 `/evidence`），并同步改写 `cwd` 与提示词中的路径，防止空上级目录暴露宿主机用户名或项目名。[^teamai-runtime-protocol]
- **评分器 `verified` vs. `best-effort` 工具隔离分层**：

| 工具 | 评分隔离等级 | 权限与沙箱实施机制 | 约束 |
| :--- | :--- | :--- | :--- |
| **Claude Code `2.1.308`** | `verified` (`read`) | `--restricted`，仅开放 Read/Grep/Glob，禁 MCP、不保存会话[^teamai-scorers] | 可评判 `isolation: verified` 评分器 |
| **codex-cli `0.163.0`** | `verified` (`read`) | 临时主目录，权限配置仅允许 shell 读证据，禁止网络与写入[^teamai-scorers] | 可评判 `isolation: verified` 评分器 |
| **OpenCode `v2.1.2`** | 条件 `verified` (`read`) | **仅当不在任何 git/hg 检出内**为 `verified`，standalone 隔离目录禁命令/编辑/网页，用后删会话[^teamai-scorers] | 在代码仓库内降级为 `best-effort` |
| **CodeBuddy / WorkBuddy / Cursor CLI / Pi / Antigravity CLI** | `best-effort` | 只读或 ask/plan 沙箱模式，部分工具会列出额外工具或留存本地历史[^teamai-scorers] | **不得**评判要求 `isolation: verified` 的评分器 |

---

### 5. 层 5：作用域继承隔离、工具目录授权与本机安全基线

- **`--inherit-user-scope` 密钥与 MCP 零继承**：项目级 Workspace 即使启用 `--inherit-user-scope`，也只合并安全资源、Recall 与非冲突环境变量；**MCP 服务定义与密钥永不从 User Scope 继承**。[^teamai-distribution]
- **`--team-ref` 试跑只读锁定**：使用 `teamai pull --team-ref <branch|tag|sha>` 固定版本期间，自动禁止 `push`、`import` 与 `source add` 等写操作，且要求独立 Workspace 未继承 User Scope 且未与 User Scope 指向同一团队仓库，防止跨项目版本与权限污染。[^teamai-distribution]
- **工具用户范围读取授权差异**：对于规则或 agent 文件夹引用的数据目录文件，**Claude Code** 通过将目录加入 `permissions.additionalDirectories`（`grant`）方式授权；Codex 等工具则通过受控 `copy` 交付。[^teamai-tool-support]
- **本机文件权限、隐私脱敏与锁安全**：
  - Hook 竞争锁超时写出的 `*.pending-<id>.jsonl` 强制设为 `0600` 权限，仅对本用户可读。[^design-team-intelligence]
  - `session push --scrub` 自动将本地仓储、主目录与临时目录路径改写为 `<repo>`、`~` 与 `<tmp>`；评审推理详情 `<dataHome>/scores/reasoning/` **永远不会发布**至 `teamai-reports`。[^teamai-dashboard][^teamai-scorers]
  - 步骤会话 `out/` 产物随 `--drain` 归档时受大小与敏感过滤约束：仅文本白名单文件经脱敏上传（单文件上限 `1 MiB`、单步上限 `10 MiB`），非文本、非 UTF-8 或超过 `64 MiB` 的文件**仅上传元数据**（名称、类型、大小、SHA-256），正文绝不离开本机。[^teamai-scorers]
  - **Dashboard 浏览器 HITL 与页面级隐私红线**：在 Agent 会话内启动的 Dashboard 会标记 `agent: true` 并**禁止批准必需审批**；后端校验 `Origin` 头可拦截跨站请求与无头 `curl`，但**不能阻止本机脚本伪造 `Origin` 头**。Dashboard 各页面（会话共享、工作流运行、评分器、基准测试、资源、会话产出）均严守不展示提示词正文、diff、转录、评审推理、MCP 环境变量值与本地路径。[^teamai-dashboard]
  - 锁故障区分进程死锁与操作系统权限报错（`Cannot acquire lock`）；运行时清理失败返回 `close_failed` 时**持续持锁**，禁止直接销毁登录状态，必须经人工确认后 `--release` 释放，防止孤儿容器继续消耗凭证。[^teamai-faq][^teamai-runtime-protocol]

---

### 6. 诚实安全边界与常见误区（What TeamAI Does NOT Enforce）

1. **`manifest/members.yaml` 不是操作系统的强制访问控制（MAC）**：上游文档明确指出，因为 Agent 以成员本人操作系统账号运行，本机进程理论上仍可修改本地配置文件或 CLI 自身；`members.yaml` 的核心价值是把角色分配变为**可审计、经 PR 评审的团队决策**。[^teamai-distribution]
2. **强隔离必须依赖外部沙箱（含本机 Benchmark 泄题警示）**：需要对高敏代码或凭据实施硬边界隔离的无人值守任务，必须在受控容器/云沙箱中运行（`--sandbox` + `strict: true`），不可把本机 `host` 驱动当作安全边界。且本机运行 Benchmark 时**主目录保持原样**（不剥离登录态/MCP），本机团队检出及 trial 旁安装副本包含 `benchmarks/` 与 check 文件，能搜索本机的 Agent **可能找到这些文件导致泄题**。[^teamai-runtime-protocol][^teamai-benchmarks]
3. **不替代企业级 IAM 与密钥管理**：`teamai` 不内置用户认证、SSO 或 Vault；仓库访问控制、分支保护与 Secret 轮换仍由 Git 平台与 CI Secret Manager 承担。[^teamai-distribution][^teamai-self-improvement]
4. **本地日志留存提示**：虽然 `scores/reasoning/` 与 `requests.jsonl`（保留 90 天）不上传团队仓库，但仍保存在成员本机磁盘上（执行最后一次 `teamai uninstall` 时会清理请求日志）。[^teamai-scorers][^teamai-dashboard]

## 开放论题验证

1. **对 [purpose.md](../../purpose.md) Thesis 1 的补充验证**：此前权限相关条款散落在 `distribution`、`runtime-protocol`、`scorers`、`benchmarks`、`tool-support` 与 `faq` 六份指南中；通过本综合节点的五层对齐与"硬隔离 vs. 治理约定"二分审计，可在单一入口完成安全与权限评估。
2. **对 [purpose.md](../../purpose.md) Thesis 3 的补充验证**：本文 100% 源自公开开源文档且不含任何私有组织标识，下游业务知识卷可通过 `vault-query --federated` 直接调用本权限模型作为组织接入 `teamai-cli` 前的安全评审检查表。

## 关联知识节点

- 核心概念：[分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [步骤运行时协议 v1 (Step Runtime Protocol)](../concepts/step-runtime-protocol.md) · [Workflow-First、默认评分器与自改进闭环](../concepts/workflow-scorer-self-improvement-loop.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 源摘要：[默认工作流与默认评分器契约摘要](../sources/teamai-workflows-and-scorers-defaults.md) · [Benchmark、Dashboard、用量上报与评分器指南摘要](../sources/teamai-measurement-guides-summary.md) · [Benchmarks 指南精编译](../sources/teamai-guide-benchmarks-digest.md) · [Scorers 指南精编译](../sources/teamai-guide-scorers-digest.md) · [Dashboard 指南精编译](../sources/teamai-guide-dashboard-digest.md) · [Reporting 指南精编译](../sources/teamai-guide-reporting-digest.md)
- 实体与模式：[TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](teamai-architecture-synthesis.md) · [TeamAI 组织提效量化与多角色基线建立指南](teamai-effectiveness-measurement-and-baseline.md)

[^teamai-distribution]: TeamAI Distribution Guide (`raw/teamai-guide-distribution.md`).
[^teamai-runtime-protocol]: TeamAI Step Runtime Protocol Guide (`raw/teamai-guide-runtime-protocol.md`).
[^teamai-scorers]: TeamAI Scorers Guide (`raw/teamai-guide-scorers.md`).
[^teamai-benchmarks]: TeamAI Benchmarks Guide (`raw/teamai-guide-benchmarks.md`).
[^teamai-workflows-readme]: TeamAI Default Workflows README (`raw/teamai-workflows-README.md`).
[^teamai-scorers-readme]: TeamAI Default Scorers README (`raw/teamai-scorers-README.md`).
[^teamai-self-improvement]: TeamAI Self-Improvement Guide (`raw/teamai-guide-self-improvement.md`).
[^teamai-tool-support]: TeamAI Tool Support Matrix (`raw/teamai-guide-tool-support.md`).
[^teamai-faq]: TeamAI FAQ & Uninstall Guide (`raw/teamai-guide-faq.md`).
[^teamai-dashboard]: TeamAI Dashboard Guide (`raw/teamai-guide-dashboard.md`).
[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^design-team-intelligence]: Team Intelligence Platform Design (`raw/teamai-design-team-intelligence-platform.md`).
