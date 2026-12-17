---
title: "Tencent teamai-cli (v0.22.0)"
type: entity
description: "腾讯开源（MIT）的 Git 驱动团队 AI 基础设施 CLI：通过单一 Git 仓库统一分发多工具 Agent 资源、沉淀团队记忆并驱动自改进闭环。"
created: "2026-12-16"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - category/ai-infrastructure
  - depth/l1-quickstart
  - diataxis/explanation
status: stable
sources:
  - id: teamai-readme
    resource: "/raw/teamai-README.zh-CN.md"
    title: "TeamAI CLI README (zh-CN)"
  - id: teamai-pkg
    resource: "/raw/teamai-package.json"
    title: "teamai-cli package.json (v0.22.0)"
  - id: teamai-overview
    resource: "/raw/teamai-product-overview.md"
    title: "TeamAI Product Overview (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:35:00Z" }
aliases:
  - "teamai-cli"
  - "TeamAI"
x-kc-complements:
  - "/wiki/entities/teamai-agent-ecosystem.md"
  - "/wiki/concepts/three-layer-teamai-architecture.md"
---

# 🔧 Tencent `teamai-cli` (`v0.22.0`)

## TL;DR
- **定位**：腾讯开源（`MIT` 许可，npm 包 `teamai-cli`，当前编译基线 `v0.22.0`）的团队 AI 基础设施 CLI，核心理念为 **Make Every Team AI Native**。[^teamai-readme][^teamai-pkg]
- **技术栈**：TypeScript + Node 20+ + tsup (ESM) + Vitest，采用 `packages/*` Monorepo 架构（含 20+ 工具适配包、Runtime 协议/沙箱包与 Git Provider 包）。[^teamai-pkg]
- **零外置数据库**：以 Git 仓库作为唯一共享后端，兼容 GitHub、GitLab、GitCode、Codeup、CNB、TGit 与私有 Git 服务。[^teamai-readme][^teamai-overview]
- **8 个二进制入口**：主命令 `teamai` 及 7 个步骤运行时/沙箱命令（`teamai-runtime-sandbox`、`teamai-sandbox-{claude,codex,codebuddy,opencode}`、`teamai-runtime-t3`、`teamai-runtime-paseo`）。[^teamai-pkg]

## 定位与核心组件

| 组件 | 路径 / 形态 | 职责 |
| :--- | :--- | :--- |
| **CLI 核心与本地看板** | `src/`、`src/dashboard/` | 初始化、分层拉取/推送、Recall 检索、用量统计、诊断修复（`doctor`）与本地 Web Dashboard |
| **工作流引擎与驱动** | `src/workflow/`、`drivers/`、`runtimes/` | 以声明式 YAML 编排 AI 步骤，经由统一步骤运行时协议在宿主机、沙箱、T3 或 Paseo 上执行 |
| **默认资源层** | `skills/`、`skill-data/`、`rules/`、`agents/`、`hooks/`、`workflows/`、`scorers/` | 内置开箱即用默认层，团队仓库按同名文件覆写 |
| **多工具适配包** | `packages/tool-*`、`packages/provider-*` | 封装 20+ 种 AI 工具配置路径、Hook 协议与 Git 托管平台 API |
| **架构守护 Lint** | `oxlint-plugin-teamai/` | 机械强制 `teamai/launch-through-workflows`、`teamai/tool-facts` 等架构不变量 |

## 边界与实证

- **成熟度分层**：`Team Execution` 层（9 类资源分发 + 工作流）为稳定核心；`Team Context`（`learnings` / `teamwiki` / `recall`，默认关闭）与 `Team Improvement`（`usage` / `sessions` / `scorers` / `benchmarks`）在官方 README 中明确标注为 **beta**。[^teamai-readme][^teamai-overview]
- **多平台与环境约束**：Node 20+ 运行时，`npm run lint` 要求 Node `^20.19` 或 `>=22.12`；Windows CI 运行单元测试子集，Hook 与 Shell 配置需专门适配。[^teamai-readme]
- **与知识编译器的正交定位**：`teamai-cli` 专注**执行态 Harness 分发与团队短周期经验捕获**，而 OKF v0.3 知识卷专注**规范态长程编译与跨文档图谱推理**，二者职责边界见 [执行态 TeamWiki 与规范态 OKF 知识卷边界](../patterns/teamai-vs-okf-vault-boundaries.md)。

## 关联知识节点

- 源摘要：[TeamAI CLI README、产品概览与 package.json 摘要](../sources/teamai-readme-and-overview.md) · [TeamAI CLI 工程契约与架构红线摘要 (AGENTS.md)](../sources/teamai-engineering-contract.md) · [Git Providers 平台适配指南精编译](../sources/teamai-guide-providers-digest.md) · [Windows 钩子与长路径指南精编译](../sources/teamai-guide-windows-digest.md)
- 兄弟实体：[TeamAI 多工具适配生态](teamai-agent-ecosystem.md)
- 核心架构：[TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md) · [分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](../synthesis/teamai-architecture-synthesis.md)

[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^teamai-pkg]: `teamai-cli` `package.json` (`raw/teamai-package.json`).
[^teamai-overview]: TeamAI Product Overview (`raw/teamai-product-overview.md`).
