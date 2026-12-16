---
title: "TeamAI CLI README、产品概览与 package.json 摘要"
type: source-summary
description: "Tencent teamai-cli v0.22.0 官方总览、三层能力体系、快速开始路径、Git 流转模型与 npm 包入口摘要。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - depth/l1-quickstart
  - diataxis/reference
status: stable
source_sha256: "082e07787f7450de7689d183ce190dc8f95061d961bb62f4fc7a987a30431047"
sources:
  - id: teamai-readme
    resource: "/raw/teamai-README.zh-CN.md"
    title: "TeamAI CLI README (zh-CN)"
  - id: teamai-overview
    resource: "/raw/teamai-product-overview.md"
    title: "TeamAI Product Overview (zh-CN)"
  - id: teamai-pkg
    resource: "/raw/teamai-package.json"
    title: "teamai-cli package.json (v0.22.0)"
  - id: teamai-getting-started
    resource: "/raw/teamai-guide-getting-started.md"
    title: "TeamAI Getting Started (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases: []
x-kc-corroborates:
  - "/wiki/entities/teamai-cli.md"
  - "/wiki/concepts/three-layer-teamai-architecture.md"
---

# 📥 TeamAI CLI README、产品概览与 package.json 摘要

## TL;DR
- 腾讯开源（MIT，`v0.22.0`，Node 20+ TypeScript ESM）：通过单一 Git 仓库管理团队的 `skills`、`rules`、`agents`、`learnings`、`models`、`MCP`、`hooks`、`workflows` 等 Agent 资源，成员一次初始化即可自动同步。[^teamai-readme]
- 产品划分三层能力：**Team Execution**（执行标准化）、**Team Context (beta)**（`learnings`、代码知识图谱、`teamwiki`）与 **Team Improvement (beta)**（`usage`、`sessions`、`scorers`、`benchmarks`）。[^teamai-readme][^teamai-overview]
- 仓库流转遵循 **PR 治理 + Hook 自动拉取**：`teamai push` 创建分支与 PR 评审合并，`SessionStart` Hook 触发 `teamai pull` 下发到各 AI 工具。[^teamai-overview]
- `package.json` 暴露 8 个可执行入口（`teamai` 主 CLI + `teamai-runtime-sandbox` / `teamai-sandbox-*` / `teamai-runtime-t3` / `teamai-runtime-paseo`）并采用 `packages/*` Monorepo 工作区。[^teamai-pkg]

## 核心条款与要点

- **零门槛接入路径**：
  - **对话式接入**：安装 `skills/teamai` 后直接对 AI 工具说 `/teamai 帮我从零搭建团队的 TeamAI` 或 `/teamai 帮我加入团队的 TeamAI`。[^teamai-readme]
  - **CLI 接入**：`npm install -g teamai-cli`，支持工作区级（默认 `teamai init <repo>`）与用户级（`--scope user`），无现有仓库时可从 `teamai-hub` 模板 Fork 起步。[^teamai-readme][^teamai-getting-started]
- **多 Git 托管平台支持**：原生支持 GitHub、GitLab、GitCode、Codeup、CNB、TGit 及通用私有 Git 服务，要求成员有分支写权限、主干保持保护。[^teamai-readme][^teamai-overview]
- **团队仓库目录契约**：`skills/<name>/SKILL.md`、`rules/*.md`、`claudemd/*.md`（或 `agentsmd/*.md`）、`agents/<name>.yaml`、`culture.md`、`env/env.yaml`、`hooks/hooks.yaml`、`mcp/mcp.yaml`、`models/models.yaml`、`docs/`、`learnings/`、`teamwiki/`。放入 `<namespace>/` 子目录的资源按角色与项目精准下发。[^teamai-overview]
- **多工具支持广度**：README 矩阵覆盖 23 个主流 AI 工具/变体（Claude Code、Codex、Cursor、CodeBuddy、WorkBuddy/Pro、Copilot CLI、OpenCode、Pi/Oh My Pi、OpenClaw、Hermes、DeepSeek Harness、Qoder/CN、Kiro、Trae/CN、ZCode、JoyCode、Muse Code、Antigravity、Grok）。[^teamai-readme]

## 关联知识节点

- 实体档案：[Tencent teamai-cli (v0.22.0)](../entities/teamai-cli.md) · [TeamAI 多工具适配生态](../entities/teamai-agent-ecosystem.md)
- 核心架构：[TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md) · [分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](../synthesis/teamai-architecture-synthesis.md)

[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^teamai-overview]: TeamAI Product Overview (`raw/teamai-product-overview.md`).
[^teamai-pkg]: `teamai-cli` `package.json` v0.22.0 (`raw/teamai-package.json`).
[^teamai-getting-started]: TeamAI Getting Started Guide (`raw/teamai-guide-getting-started.md`).
