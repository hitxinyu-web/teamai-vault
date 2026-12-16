---
title: "TeamAI 多工具适配生态"
type: entity
description: "teamai-cli 覆盖的 20+ 主流 AI 编程工具适配矩阵、四级证据标识（v/s/d/t）、工具实例白名单与主目录环境变量映射。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - ecosystem/ai-agents
  - depth/l1-quickstart
  - diataxis/reference
status: stable
sources:
  - id: teamai-tool-support
    resource: "/raw/teamai-guide-tool-support.md"
    title: "TeamAI Tool Support Matrix (zh-CN)"
  - id: teamai-readme
    resource: "/raw/teamai-README.zh-CN.md"
    title: "TeamAI CLI README (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases:
  - "Tool Support Matrix"
x-kc-complements:
  - "/wiki/entities/teamai-cli.md"
  - "/wiki/patterns/multi-tool-delivery-and-hook-boundaries.md"
---

# 🧩 TeamAI 多工具适配生态

## TL;DR
- **广覆盖与单一真相**：`teamai-cli` 通过 `src/tools.ts` 工具描述表自动生成工具支持矩阵，覆盖 **23+ 个公开与内部变体 AI 编程工具**（含 Claude Code、Codex、Cursor、CodeBuddy、OpenCode、Antigravity、DeepSeek Harness、Grok 等）。[^teamai-tool-support][^teamai-readme]
- **诚实的四级实证标识**：矩阵对每条路径与能力标注依据——`v`（实测验证）、`s`（读过工具源码）、`d`（依据工具文档）、`t`（仅来自 teamai 自身代码），避免"虚假全兼容"。[^teamai-tool-support]
- **一等公民全栈能力**：Claude Code、Codex、CodeBuddy、WorkBuddy、OpenCode 与 **Antigravity** 同时具备 Team Execution、Team Context 与 Team Improvement（含 Benchmark）全链路支持。[^teamai-readme]
- **工具实例严格白名单**：团队自定义工具实例仅允许扩展 **Claude Code (`claude`)、Codex CLI (`codex`)、Grok (`grok`)** 三种，其余工具一律拒绝。[^teamai-tool-support]

## 定位与核心组件

### 代表性工具配置投递对照（User Scope vs. Project Scope）

| 工具 | 用户级主目录 | 项目级 Skills / Rules / MCP | 关键能力差异 |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude` (`CLAUDE_CONFIG_DIR`) | `.claude/rules` · `.mcp.json` | 唯一通过 `permissions.additionalDirectories` (`grant`) 授权读取数据目录引用的工具；全栈 `✓v` |
| **Codex CLI** | `~/.codex` (`CODEX_HOME`) | `session hook` 注入规则 · `.codex/config.toml` | 规则写入指令块（始终生效，不按路径限定）；支持 `additionalContextLimit` |
| **Cursor** | `~/.cursor` | `.cursor/rules` · `.cursor/mcp.json` | 不支持 `models` 下发与 Benchmark；CLI 侧 Recall 实测 `✗v`（Cursor IDE 为 `✓v`）；拒绝 agent hooks |
| **Antigravity** | `~/.gemini/config` | `.agents/skills` · `.agents/rules` · `.agents/plugins/teamai/mcp_config.json` | 全栈支持（含 Benchmark）；会话读取暂不报模型名导致费用显示 unpriced |
| **OpenCode** | `~/.config/opencode` | `.opencode/skills` · `opencode.json` | 通过 `opencode-plugin` 桥接团队 Hook，支持全栈能力 |
| **DeepSeek Harness** | `~/.dsh` (`DSH_HOME`) | `session hook` 注入规则 | 无独立 `agents` 下发；无 HTTP agent hooks；zstd 会话文件需高于 Node 20 的版本 |

## 边界与实证

- **规则按路径限定差异**：Codex、OpenCode、Pi、OpenClaw、Hermes、DeepSeek Harness、ZCode、JoyCode、Muse Code 的 rules 写入指令块文件，**始终生效、不支持按文件路径 glob 限定**。[^teamai-readme][^teamai-tool-support]
- **迁移后主目录自动注入**：工作流步骤启动时，`teamai` 仅为 5 个工具自动注入其记录的主目录环境变量——`claude` (`CLAUDE_CONFIG_DIR`)、`codex` (`CODEX_HOME`)、`pi` (`PI_CODING_AGENT_DIR`)、`codebuddy` (`CODEBUDDY_CONFIG_DIR`)、`grok` (`GROK_HOME`)；其余工具沿用当前 shell 变量。[^teamai-tool-support]
- **多团队切换清理例外**：Hermes 与 OpenClaw 的 user scope 与各项目共用唯一 skill 目录（如 `~/.hermes/skills`），切换团队时旧团队 skill 不会自动删除，需人工确认清理。[^teamai-tool-support]

## 关联知识节点

- 实体档案：[Tencent teamai-cli (v0.22.0)](teamai-cli.md)
- 工程模式：[多工具投递路径与 Hook 等待边界](../patterns/multi-tool-delivery-and-hook-boundaries.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)
- 核心概念：[分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [步骤运行时协议 v1](../concepts/step-runtime-protocol.md)

[^teamai-tool-support]: TeamAI Tool Support Matrix (`raw/teamai-guide-tool-support.md`).
[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
