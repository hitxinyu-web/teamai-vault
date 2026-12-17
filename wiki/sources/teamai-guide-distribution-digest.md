---
title: "Distribution 分发机制指南精编译（作用域、版本固定、团队脚本与角色交集）"
type: source-summary
description: "raw/teamai-guide-distribution.md（387 行）逐行精编译：作用域与 --team-ref 固定、多仓库 3 层扫仓、claudemd vs agentsmd、5 生命周期脚本、members.yaml 与 namespaceMerge: intersect。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/distribution
  - architecture/governance
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "5d44bf2ad5e00976d048979f8edee33aadf4bfc33504992317dc56b15bbdce61"
sources:
  - id: teamai-distribution
    resource: "/raw/teamai-guide-distribution.md"
    title: "TeamAI Distribution Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:20:00Z" }
aliases:
  - "TeamAI Distribution Guide Digest"
  - "namespaceMerge & members.yaml"
x-kc-extends:
  - "/wiki/concepts/layered-distribution-and-scopes.md"
x-kc-corroborates:
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
---

# 📥 Distribution 分发机制指南精编译（作用域、版本固定、团队脚本与角色交集）

## TL;DR
- **作用域、工作树与多仓工作区**：linked worktree 共用配置/数据但各自投递（非 Git-hook 创建的工作树于首次会话后台就绪）；多仓库工作区 `teamai pull` 向下最多扫描 **3 层**并在仓根停止（相同资产投递一次，冲突内容 **held** 暂缓，他团队子仓排除）。[^teamai-distribution]
- **`--team-ref` 版本固定与限制**：仅限独立 Git Workspace（**禁**用 User Scope、**禁**继承 User Scope、**禁**同团队双装、**禁** HTTP/self、`--dry-run`）；分支跟进、tag/SHA 固定且须远程可达；固定期禁止 `push`、`source add/remove` 与写团队 wiki 的 `import`（仍上报用量与 learnings），不完整退出码为 `1`。[^teamai-distribution]
- **角色刚性分配与 `namespaceMerge: intersect`**：`manifest/members.yaml` 从团队默认分支读取（防本地篡改，CI 须按 `git config user.name` 登记），存在时拒绝 `roles set` 且 Dashboard 只读；`roleRequiredNamespaces` 为单层目录名且标签订阅不可绕过；`namespaceMerge: intersect` 以角色作上限、项目收窄当前目录，但 **`learnings` 始终保持并集**。[^teamai-distribution]
- **`claudemd/` vs. `agentsmd/` 与 5 个 Node 生命周期脚本**：两目录并存时同名以 `agentsmd/` 优先；`teamai.yaml` `scripts` 支持 `preInit`、`postInit`、`prePull`、`postPull`（等 90s 转后台）、`postDeploy`（每新建 worktree/子模块仅跑一次，等 15s），由 CLI 自带 Node 跑且拒绝仓外软链。[^teamai-distribution]

---

## 核心条款与要点

### 1. Codex 上下文限额、工作树、多仓工作区与 `--team-ref`

- **Codex `additionalContextLimit`**：在 `hooks/hooks.yaml` 的团队 hook 上配置非负整数（`0` 不截断，省略默认 `2,500` token；合并到同一 Codex dispatcher 时取显式最大值或任一 `0` 不截断），`teamai doctor` 可核验。[^teamai-distribution]
- **多工作树与子模块**：Git checkout hook 确保新建 linked worktree 准备就绪后命令才返回；Claude `EnterWorktree` 与 Codex CLI 等不触发 Git hook 的工具在首次开会话或用工具时后台自动准备。superproject 子模块克隆继承原始配置并独立记录 hook 所有权。[^teamai-distribution]
- **`--team-ref` 版本固定**：保存于该 workspace 本地配置，用默认分支名（如 `main`）解除固定；切换版本时未修改副本自动清理、本地修改保留；解除后可用 `teamai push --dry-run` 预览待提交修改。[^teamai-distribution]
- **包含多仓库的 Workspace**：`teamai pull` 在父目录最多下探 3 层寻找已初始化仓库并在仓根截断；相同 skill/agent/hook/env/MCP 只发一次，内容不同则暂缓（held）并各自保留一份。[^teamai-distribution]

---

### 2. 仓库形态、`claudemd/` vs. `agentsmd/` 与生命周期脚本

- **三态仓库与 `submodules`**：独立团队仓（`teamai.yaml` 在根目录）、`self` 模式（`.teamai/teamai.yaml` 带 `mode: self`，支持 `push` 14+ 类资产）及 Git 子模块发 skill（`submodules: true`）。[^teamai-distribution]
- **共享指令目录**：`claudemd/` 与 `agentsmd/` 布局与格式完全一致；并存时两目录均收集，同名文件以 **`agentsmd/` 优先**（`teamai doctor` 报出投递与跳过结果）。[^teamai-distribution]
- **5 个团队 Node 脚本（`scripts:`）**：
  - 注入环境变量：`TEAMAI_REPO`、`TEAMAI_SCOPE`（`user`/`project`）、`TEAMAI_CHECKOUT`、`TEAMAI_MAIN_CHECKOUT`、`TEAMAI_PROJECT`。
  - 时序与降级：`preInit` / `postInit`（在非交互/CI/`TEAMAI_NONINTERACTIVE` 自动跳过；`postInit` 结束后再同步一次 MCP）；`prePull` / `postPull`（inline pull 不跑，等 **90 秒**后转后台，失败记 `~/.teamai/debug.log`）；`postDeploy`（仅在每个新建 linked worktree/子模块首次交付后跑一次，等 **15 秒**）；均可经 `teamai script run <hook>` 重跑，脚本失败不阻断 `init`/`pull`。[^teamai-distribution]

---

### 3. 角色/项目分发、`members.yaml`、`roleRequiredNamespaces` 与 `namespaceMerge`

- **资源目录契约**：`manifest/roles.yaml` 可声明 `knowledge` / `skills` / `agents` / `benchmarks`（以及评分器指南中的 `scorers`）；`manifest/projects.yaml` 另可单独声明 `learnings`、`env`、`hooks`、`mcp`、`models`、`docs`、`wiki`（值对应 `teamai import` 的 `project:` slug）。基准套件须置于 `benchmarks/<ns>/<suite>/`（禁止直接放 `benchmarks/<ns>/SUITE.yaml`）。`repo.localPath` 支持 `~/` 与 Windows 原生 `~\` 写法。[^teamai-distribution]
- **`manifest/members.yaml`**：首位为主角色、其余为附加角色，未列出成员持 `default`（默认 `[]`），仅收共享资源；CI Runner 须按其 `git config user.name`（如 `acme-runner`）登记；`teamai roles list --json` 返回 `source`（`assigned`/`default`/`local`/`none`）。文件仅从已拉取默认分支读取，本机篡改无效；注意它提供**经 PR 评审的团队决策**，非操作系统进程级强沙箱。[^teamai-distribution]
- **`roleRequiredNamespaces` 与 `enforced` 规则**：`sharing.skills.roleRequiredNamespaces` 限单层目录名，标签订阅不能绕过，缺失角色时跳过并提示 `roles set`；配合 `sharing.rules.enforced: [set-your-role]` 强制提醒成员设角色。[^teamai-distribution]
- **`namespaceMerge: intersect`（默认 `union`）**：角色作为可见范围评审上限，当前目录激活的项目将其收窄至二者交集；任一轴为空则退化到另一轴；角色未列出的项目命名空间丢弃；**`learnings` 始终保持并集**以保障经验检索与贡献路由一致。[^teamai-distribution]

---

### 4. 同名技能冲突、标签、跨团队订阅与 HTTP 源

| 场景 | 生效优先级与处理规则 |
| :--- | :--- |
| **根目录 vs. 命名空间同名技能** | 设了角色：以角色命名空间覆盖根目录（根目录仅能通过标签到达且会被活跃命名空间同名副本取代）；未设角色且未配 `roleRequiredNamespaces`：根目录优先，两个命名空间间按名称字母序优先；团队提交未变时加 `teamai pull --force` 立即切换 |
| **标签订阅（`tags.yaml`）** | `teamai tags add` 打标、`teamai tags subscribe` 订阅；未订阅时标签不生效 |
| **Git 跨团队订阅** | 对方在 `teamai.yaml` `publicSkills` 暴露；本方 `teamai source add <url> --name <n>` + `push` 生效（可 `list`/`browse`/`remove`） |
| **HTTP 源（`source add-http`）** | 每个安装限 1 个 HTTP 源，禁与 `init --http` 共用；Agent 凭证（`sk-`）须带 `--agent <tool>` 分别存储；工作区须运行 `teamai bind-project`（或不绑定加 `--skip`）才同步 |

---

## 关联知识节点

- 核心概念：[分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 配置与综合：[Sharing 指南精编译](teamai-guide-sharing-digest.md) · [Reference 配置参考精编译](teamai-guide-reference-digest.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)

[^teamai-distribution]: TeamAI Distribution Guide (`raw/teamai-guide-distribution.md`).
