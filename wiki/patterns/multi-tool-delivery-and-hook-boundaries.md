---
title: "多工具投递路径、Hook 等待预算与常见边界"
type: pattern
description: "跨 Claude Code、Codex、Cursor、Antigravity 等多工具落地 teamai-cli 时的配置投递、Hook 性能预算、worktree 交付与规则差异速查。"
created: "2026-12-16"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - pattern/operations
  - depth/l2-operations
  - diataxis/reference
status: stable
sources:
  - id: teamai-tool-support
    resource: "/raw/teamai-guide-tool-support.md"
    title: "TeamAI Tool Support Matrix (zh-CN)"
  - id: teamai-distribution
    resource: "/raw/teamai-guide-distribution.md"
    title: "TeamAI Distribution Guide (zh-CN)"
  - id: teamai-agents-md
    resource: "/raw/teamai-AGENTS.md"
    title: "TeamAI CLI AGENTS.md"
  - id: teamai-windows
    resource: "/raw/teamai-guide-windows.md"
    title: "TeamAI Windows Hooks Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:35:00Z" }
aliases: []
x-kc-complements:
  - "/wiki/entities/teamai-agent-ecosystem.md"
  - "/wiki/concepts/layered-distribution-and-scopes.md"
---

# 🛠️ 多工具投递路径、Hook 等待预算与常见边界

## TL;DR
- **Hook 等待预算意识**：每次 Hook 与 `pull` 都会阻塞 Agent 会话启动，团队脚本与自定义 Hook 应尽量将非关键逻辑后置（`prePull`/`postPull` 上限 90s，超时转后台；`postDeploy` 上限 15s）。[^teamai-agents-md][^teamai-distribution]
- **Worktree 交付双路径**：常规 `git worktree` 由 Git checkout hooks 在命令返回前自动拉取资源；不跑 Git hooks 的工具（Claude Code `EnterWorktree`、Codex CLI）则在首次会话/工具调用时后台补齐。[^teamai-distribution]
- **Codex 专属上下文限流**：可在 `hooks/hooks.yaml` 单个 Hook 上配置 `additionalContextLimit`（默认 2,500 token，`0` 表示不截断），其他工具自动忽略。[^teamai-distribution]
- **共享指令目录平滑迁移**：`claudemd/` 与 `agentsmd/` 语义等价且可共存；同名文件 **`agentsmd/` 覆盖 `claudemd/`**，用 `teamai doctor` 核验。[^teamai-distribution]

## 适用场景
- 团队内部同时混用 Claude Code、Codex、Cursor、CodeBuddy、Antigravity、DeepSeek Harness 等多种工具，需要排查"为什么某个规则/Hook/MCP 在 A 工具生效、在 B 工具未生效"。
- 团队配置 Git worktree、子模块或父级 Workspace 多仓库协同开发时遇到资源未下发或冲突暂缓（`held`）。

## 症状/参数速查矩阵

| 症状 / 需求 | 根因或机制 | 处理方式 / 核验命令 |
| :--- | :--- | :--- |
| **Codex / OpenCode / DeepSeek Harness 规则忽略路径 glob** | 这些工具将 rules 拼入单一指令块文件（`AGENTS.md` 等），始终全局生效 | 编写规则时明确适用条件文本，不依赖路径 glob 过滤 |
| **Cursor 中 agent hook 或 CLI recall 不生效** | teamai 拒绝 Cursor 格式的 agent hooks；Cursor CLI 侧 recall 为 `✗v`（仅 Cursor IDE 为 `✓v`） | 区分 Cursor IDE 与 CLI 场景，避免在 Cursor 下依赖 agent hooks |
| **工作区同时初始化了父目录和子仓，某 skill 未更新** | 两个子仓提供同名不同内容条目，父 Workspace 将其 **held（暂缓）** | 在团队仓库统一内容或重命名；进入单个子仓仍生效各自版本 |
| **非-self Workspace 的内置 hooks 出现在 `~/`** | 为让 `hook-dispatch` 按 `cwd` 门控路由，内置 hooks 统一注入 HOME | 属正常设计；卸载前若无其他安装需执行 `teamai hooks remove` |
| **Codex 截断了团队 Hook 注入的上下文** | Codex 默认截断阈值 2,500 token | 在 `hooks/hooks.yaml` 对应条目设置 `additionalContextLimit: 0`（或更高值），用 `teamai doctor` 检查 |
| **Windows 钩子不触发 / 落入 WSL 或 `pull` 长路径失败** | 缺 Git for Windows 时裸 `bash` 触发 WSL 启动器；`TEAMAI_HOOK_DIR` 含空格未加引号；刷新先检出全仓再按角色过滤 | 安装 Git for Windows 后运行 `teamai hooks inject` 并用 `git\bin\bash.exe` 实测；脚本对 `"${TEAMAI_HOOK_DIR}/..."` 加引号；确认 git 未写死 `core.longpaths=false`[^teamai-windows] |

## 预防不变量
1. **以 `teamai doctor` 为唯一现场诊断入口**：排查工具主目录、`claudemd/` vs `agentsmd/` 冲突、`additionalContextLimit` 与被排除的 Workspace 子项均先跑 `teamai doctor`。[^teamai-distribution]
2. **禁止假设 User Scope 会把 MCP/密钥带入 Workspace**：即使开启 `--inherit-user-scope`，MCP 与密钥仍严格隔离在 Workspace 内，防止跨项目凭据越权。[^teamai-distribution]
3. **环境变量不泄漏**：开发或调试 teamai 本身时绝不对真实 `HOME` 执行 `init`/`pull`，统一使用隔离世界（`verify:world`）。[^teamai-agents-md]

## 关联知识节点

- 实体档案：[TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md)
- 核心概念：[分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md)
- 姐妹模式：[锁文件、诊断修复与安全卸载排坑](lock-uninstall-and-troubleshooting.md)
- 源摘要：[Windows 钩子与长路径指南精编译](../sources/teamai-guide-windows-digest.md)

[^teamai-tool-support]: TeamAI Tool Support Matrix (`raw/teamai-guide-tool-support.md`).
[^teamai-distribution]: TeamAI Distribution Guide (`raw/teamai-guide-distribution.md`).
[^teamai-agents-md]: TeamAI CLI `AGENTS.md` (`raw/teamai-AGENTS.md`).
[^teamai-windows]: TeamAI Windows Hooks Guide (`raw/teamai-guide-windows.md`).
