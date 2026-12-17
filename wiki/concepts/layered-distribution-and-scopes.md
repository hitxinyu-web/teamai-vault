---
title: "分层分发、作用域与版本固定"
type: concept
description: "解析 teamai-cli 的三层资源解析、User/Workspace/Self 三模式、角色与项目命名空间、--team-ref 版本固定与团队生命周期脚本。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - architecture/distribution
  - depth/l2-operations
  - diataxis/explanation
status: stable
sources:
  - id: teamai-distribution
    resource: "/raw/teamai-guide-distribution.md"
    title: "TeamAI Distribution Guide (zh-CN)"
  - id: teamai-faq
    resource: "/raw/teamai-guide-faq.md"
    title: "TeamAI FAQ & Uninstall (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases:
  - "Layered Distribution"
x-kc-complements:
  - "/wiki/concepts/three-layer-teamai-architecture.md"
  - "/wiki/patterns/multi-tool-delivery-and-hook-boundaries.md"
---

# 💡 分层分发、作用域与版本固定

## TL;DR
- **三层覆盖解析**：`teamai pull` 按 **teamai 内置默认层 → 团队仓库根目录（发给所有人） → 激活的角色/项目命名空间（`<namespace>/`）** 逐层解析并精准投递到成员的每个 AI 工具。[^teamai-distribution]
- **三种仓库与作用域模式**：支持 **User Scope**（`~/` 全局生效）、**Workspace Scope**（独立团队仓库挂接到项目目录，可选 `--inherit-user-scope` 继承用户层安全资源）与 **Self Mode**（业务仓库自身 `.teamai/teamai.yaml` 即团队仓库）。[^teamai-distribution][^teamai-faq]
- **安全灰度（`--team-ref`）**：在独立 Workspace 安装下可用 `teamai pull --team-ref <branch|tag|sha>` 固定试跑团队分支，固定期间自动禁写 `push` / `import` / `source add`，切换时保留成员本地修改过的副本。[^teamai-distribution]
- **五阶段团队生命周期脚本**：`teamai.yaml` 可声明 `preInit`、`postInit`、`prePull`、`postPull`、`postDeploy` 五类 Node 脚本（不经 shell、禁止仓库外符号链接、失败不阻断 init/pull）。[^teamai-distribution]

## 第一性原理与定义

不同规模的研发组织既需要公司级通用规范（如安全编码、基础 MCP），又需要按职能（前端/后端/SRE）和具体业务服务隔离专属技能与环境变量。TeamAI 通过 **Scope（安装边界）× Manifest（`roles.yaml` / `projects.yaml` 命名空间）** 正交矩阵，在单一团队仓库内实现零复制的精准路由。[^teamai-distribution]

## 核心机制（表/Mermaid）

```mermaid
flowchart LR
    D["1. teamai 内置默认层<br/>(workflows/ scorers/ rules/)"] --> R["2. 团队仓库根目录<br/>(未进 namespace，全员接收)"]
    R --> NS["3. Role & Project Namespace<br/>(manifest/roles.yaml & projects.yaml)"]
    NS --> WS["Workspace / User Scope 投递<br/>(支持 linked worktree & submodule)"]
```

### 作用域组合与边界矩阵

| 模式 | 初始化命令 | 资源落点 | 继承与隔离规则 |
| :--- | :--- | :--- | :--- |
| **User Scope** | `teamai init <repo> --scope user` | `~/` 各工具用户目录 | 作用于本机所有未单独配置 Workspace 的项目 |
| **Workspace Scope（默认隔离）** | `teamai init <repo>` | 当前项目各工具目录 | 当前目录命中 Workspace 时跳过 User Scope；支持 `--team-ref` 版本固定 |
| **Workspace + 继承 User** | `teamai init <repo> --inherit-user-scope` | 组合 User + Workspace | 合并安全资源、Recall 结果与环境变量（同名 key 以 Workspace 优先）；**MCP 与密钥永不从 User 继承** |
| **Self Mode** | `teamai init .` | 业务仓库 `.teamai/` | `mode: self`，团队配置随业务仓库同版本演进；不支持 `--team-ref` |
| **父级 Workspace 聚合子仓** | 在父目录 `ws/` 执行 `teamai pull` | 向上聚合最多 3 层已初始化子仓 | 同名且同内容只投递一次；**同名不同内容自动暂缓（held）** 并提示冲突；使用其他团队仓库的子仓被排除 |

### 角色与项目命名空间能力边界
- **Role（`manifest/roles.yaml`）**：可声明 `knowledge`（含 `rules/<ns>/` 与 `claudemd/<ns>/` 或 `agentsmd/<ns>/`）、`skills`、`agents`、`benchmarks` 等命名空间。[^teamai-distribution]
- **Project（`manifest/projects.yaml`）**：除角色支持项外，还可独立声明 `learnings`、`env`、`hooks`、`mcp`、`models`、`docs`、`wiki`。[^teamai-distribution]

## 实操约束与反例

- **`--team-ref` 的严格前置条件**：仅限独立 Workspace 安装，且**未继承 User Scope、且 User Scope 未指向同一团队仓库**（防止多个工作区共用同一份 user 团队仓副本导致版本污染）；不能与 `--dry-run` 同时使用。[^teamai-distribution]
- **团队脚本超时与非交互降级**：`preInit`/`postInit` 在无终端、`CI` 或 `TEAMAI_NONINTERACTIVE` 下自动跳过；`prePull`/`postPull` 最多等待 90s（超时转后台），`postDeploy` 最多等待 15s 且对每个新建 worktree/submodule 仅执行一次。[^teamai-distribution]
- **共享指令目录优先级**：仓库同时存在 `claudemd/` 与 `agentsmd/` 时都会收集，同名文件以 **`agentsmd/` 优先**，可用 `teamai doctor` 核验实际投递来源。[^teamai-distribution]

## 关联知识节点

- 核心概念：[TeamAI 三层能力体系与双通道流转](three-layer-teamai-architecture.md) · [步骤运行时协议 v1](step-runtime-protocol.md)
- 源摘要：[Distribution 分发机制指南精编译](../sources/teamai-guide-distribution-digest.md) · [Sharing 指南精编译](../sources/teamai-guide-sharing-digest.md) · [Reference 配置参考精编译](../sources/teamai-guide-reference-digest.md)
- 工程模式：[多工具投递路径与 Hook 等待边界](../patterns/multi-tool-delivery-and-hook-boundaries.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)
- 顶层综合：[TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md)

[^teamai-distribution]: TeamAI Distribution Guide (`raw/teamai-guide-distribution.md`).
[^teamai-faq]: TeamAI FAQ & Uninstall Guide (`raw/teamai-guide-faq.md`).
