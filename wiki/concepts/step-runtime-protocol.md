---
title: "步骤运行时协议 v1 (Step Runtime Protocol)"
type: concept
description: "解析 teamai-cli 通过 stdin/stdout JSON 行驱动沙箱、T3、Paseo 等外部步骤运行时的协议 v1：能力声明、凭据隔离、recover 恢复与 close 释放语义。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - architecture/runtime-protocol
  - depth/l3-principles
  - diataxis/explanation
status: stable
sources:
  - id: teamai-runtime-protocol
    resource: "/raw/teamai-guide-runtime-protocol.md"
    title: "TeamAI Step Runtime Protocol Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases:
  - "Step Runtime Protocol"
x-kc-complements:
  - "/wiki/concepts/workflow-scorer-self-improvement-loop.md"
  - "/wiki/entities/teamai-agent-ecosystem.md"
---

# 💡 步骤运行时协议 v1 (`Step Runtime Protocol`)

## TL;DR
- **跨边界统一抽象**：当工作流步骤需要运行在容器、远端服务或专用应用（自带实现：**Sandbox**、**T3**、**Paseo**）时，`teamai` 将步骤运行时作为子进程启动，经由 **stdin/stdout JSON 行协议（`protocol: 1`）** 双向通信。[^teamai-runtime-protocol]
- **严格 Schema 与能力协商**：`init` 握手使用 `@teamai/runtime-protocol` 的 zod Schema 严格校验（出现未知键即拒启）；运行时通过 `can`（`workspace`、`tools`、`default_tool`、`env`、`unattended`）与 `unavailable` 声明可用工具及不可用原因，支持自动降级到驱动链中的下一个运行时。[^teamai-runtime-protocol]
- **凭据不落盘与防泄漏**：`init` 仅传递凭据名而不传值；真实密钥随 `open`/`exec`/`prompt` 注入进程环境，严禁写盘或打日志；`init.homeEnv` 为必填字段，缺失时以 `runtime_protocol` 拒启，防止工具误读宿主机真实主目录。[^teamai-runtime-protocol]
- **崩溃可恢复与防幽灵容器**：提供独立 `mode: "recover"` 仅凭本地日志响应 `reattach`/`cancel`/`collect`/`close`；`close_failed` 会保留登录锁并标记"未关闭"，防止强删导致孤儿容器继续消耗凭证。[^teamai-runtime-protocol]

## 第一性原理与定义

工作流引擎的核心挑战在于**解耦"编排逻辑"与"执行隔离环境"**。同一份工作流 YAML 可能在开发者本机（`host`/`tools`）、Docker/云沙箱（`sandbox`）或外部 Agent 应用（`T3`/`Paseo`）上运行。协议 v1 将所有执行环境抽象为统一的 `StepRuntime` 状态机（`init → open → exec/prompt → collect → close`），同时将幂等重连（`reattach`）与故障恢复（`recover`）内置为一等原语。[^teamai-runtime-protocol]

## 核心机制（表/Mermaid）

```mermaid
sequenceDiagram
    participant T as teamai Workflow Engine
    participant R as Step Runtime (stdio JSONL)
    T->>R: init (protocol:1, mode, options, homeEnv, instances, credential names)
    R-->>T: init ok (can, unavailable, ownLogins, permissions)
    T->>R: open (op, run, attempt, tool, view, credentials)
    R-->>T: accepted (handle) → ready (display url/label)
    T->>R: exec / prompt (op, handle, argv/prompt, env, unset, credentials)
    R-->>T: accepted → output* → exited / finished
    T->>R: collect (handle)
    T->>R: close (handle [, release:true])
    R-->>T: closed (或 close_failed)
```

### 协议核心请求与故障语义矩阵

| 请求 / 字段 | 职责与不变量 | 异常与恢复语义 |
| :--- | :--- | :--- |
| **`init` + `homeEnv`** | 协商能力与工具主目录环境变量映射 | 缺少 `homeEnv` 报 `runtime_protocol`；未知选项报 `bad_option`；工具不可用放 `unavailable` 触发 `tool_unavailable` 或链式回退 |
| **`ownLogins`** | 声明运行时自身保管登录态（如预登录沙箱） | `teamai` 不复制本机登录文件，也不发送对应登录环境变量（驱动显式声明变量除外） |
| **`permissions: full-access`** | 运行时免权限提示运行某工具 | 沙箱外记录隔离等级为 `none` 并警告；`permissions: unattended` 步骤仍强制要求 `isolation: sandbox, strict: true` |
| **`mode: "recover"`** | 驱动被杀后 `workflow cancel` 的专用恢复模式 | 不做登录/工具检查，只读自身原子日志响应 `reattach`/`cancel`/`collect`/`close`，避免远端宕机卡死取消流程 |
| **`cancel_failed` vs. `close_failed`** | 精确区分"未能停掉作业"与"未能清理环境" | `cancel_failed` 后不 `collect` 也不 `close`；`close_failed` 持续持锁，需人工确认无残留后 `workflow cancel <run> --release <attempt>` 发送 `release: true` 强释 |

## 实操约束与反例

- **纯提示运行时的 `exec: false` 一致性**：像 T3、Paseo 这类不执行 shell 命令的运行时，必须在 `RUNTIME.yaml` 中声明 `exec: false` 且与 `init` 返回的 `can.exec: false` 一致；若声明冲突，启动直接失败。[^teamai-runtime-protocol]
- **反例（切勿在非 `cancel_failed` 错误码上复用取消失败）**：紧跟 `cancel` 返回任何其他 `failed` 错误码，引擎都会认为作业已终止并立即执行 `collect` 与 `close`，从而错误清理仍在运行的容器。[^teamai-runtime-protocol]
- **工具默认回退禁令**：步骤未指定工具且 9 级优先级链均未命中时，以 `tool_unconfigured` 明确失败，**绝不偷偷退回宿主机上找到的第一个已安装工具**。[^teamai-runtime-protocol]

## 关联知识节点

- 核心概念：[Workflow-First、默认评分器与自改进闭环](workflow-scorer-self-improvement-loop.md) · [分层分发、作用域与版本固定](layered-distribution-and-scopes.md)
- 源摘要：[Sandbox 运行时指南精编译](../sources/teamai-guide-runtime-sandbox-digest.md) · [Workflow 进阶指南精编译](../sources/teamai-guide-workflow-advanced-digest.md)
- 实体档案：[TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md)
- 工程模式：[锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)
- 顶层综合：[TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md)

[^teamai-runtime-protocol]: TeamAI Step Runtime Protocol Guide (`raw/teamai-guide-runtime-protocol.md`).
