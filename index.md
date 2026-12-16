---
okf_version: "0.3"
title: "teamai-vault 主索引 (Master Index)"
description: "Tencent teamai-cli (v0.22.0) 公开纯净室 OKF v0.3 知识卷总目录，覆盖源摘要、实体档案、核心架构概念、工程排坑模式与顶层综合。"
---

# 🗂️ 主索引（`teamai-vault` Master Index）

本页为 **`teamai-vault`** 的 Agent 渐进披露主目录（人类按 **L1 → L2 → L3** 循序阅读请直接看 [README.md](README.md)）。

---

## 📥 原始源摘要（`wiki/sources/`）

| 源摘要 | 深度 · Diátaxis | 一句话摘要 |
| :--- | :--- | :--- |
| [TeamAI CLI README、产品概览与 package.json 摘要](wiki/sources/teamai-readme-and-overview.md) | `l1` · `reference` | `teamai-cli v0.22.0` 总览、三层能力、快速开始、8 个 bin 入口与目录契约摘要。 |
| [TeamAI CLI 工程契约与架构红线摘要 (AGENTS.md)](wiki/sources/teamai-engineering-contract.md) | `l2` · `reference` | Workflow-First、禁止工作流外直调 AI、Scorer 唯一评判、11 维检查表与 Verify World 摘要。 |
| [Git 原生记忆与团队智能平台历史设计稿摘要](wiki/sources/teamai-memory-and-intelligence-designs.md) | `l3` · `reference` | 2026-03 两份核心设计稿脉络与相对 v0.22.0 现行实现的 4 项架构演进对照。 |
| [默认工作流与默认评分器契约摘要](wiki/sources/teamai-workflows-and-scorers-defaults.md) | `l2` · `reference` | `inputs/outputs` 接口、`invoke` 三级控制、`teamai-routing`/`teamai-adoption` 与 Fail-Closed 覆写校验。 |
| [Benchmark、Dashboard、用量上报与评分器指南摘要](wiki/sources/teamai-measurement-guides-summary.md) | `l2` · `reference` | `team: none`/`without` 消融、`sessions-to-tasks`、Dashboard 改进中心、会话产出与 `verified` 隔离级别摘要。 |

---

## 🏢 实体档案（`wiki/entities/`）

| 实体 | 深度 · Diátaxis | 核心定位 |
| :--- | :--- | :--- |
| [Tencent teamai-cli (v0.22.0)](wiki/entities/teamai-cli.md) | `l1` · `explanation` | 腾讯开源（MIT）Git 驱动团队 AI 基础设施 CLI、Monorepo 结构与能力边界。 |
| [TeamAI 多工具适配生态](wiki/entities/teamai-agent-ecosystem.md) | `l1` · `reference` | 23+ AI 编程工具投递路径、四级实证标识（`v/s/d/t`）、实例白名单与主目录变量。 |

---

## 💡 核心概念与架构（`wiki/concepts/`）

| 概念 | 深度 · Diátaxis | 核心架构 / 论点 |
| :--- | :--- | :--- |
| [TeamAI 三层能力体系与双通道流转](wiki/concepts/three-layer-teamai-architecture.md) | `l1` · `explanation` | Execution / Context / Improvement 三层闭环与主干 PR vs. 孤儿分支双通道流转。 |
| [分层分发、作用域与版本固定](wiki/concepts/layered-distribution-and-scopes.md) | `l2` · `explanation` | Default→Root→Namespace 三层解析、User/Workspace/Self 模式、`--team-ref` 与团队脚本。 |
| [Git 原生团队记忆、Recall 排序与代码知识图谱](wiki/concepts/git-native-memory-and-recall.md) | `l2` · `explanation` | 本地增量 `Intl.Segmenter` BM25、4 类 `related:` 边、双重采纳置信度、剪枝/晋升与 `teamwiki/`。 |
| [Workflow-First、默认评分器与自改进闭环](wiki/concepts/workflow-scorer-self-improvement-loop.md) | `l2` · `explanation` | 声明式工作流、评分器与 Judge-Human 一致率、`self-improvement` 回归 PR 双臂矩阵验证。 |
| [步骤运行时协议 v1 (Step Runtime Protocol)](wiki/concepts/step-runtime-protocol.md) | `l3` · `explanation` | stdin/stdout JSONL 协议 v1、能力协商、凭据隔离、`recover` 模式与 `close_failed` 语义。 |

---

## 🛠️ 工程模式与排坑（`wiki/patterns/`）

| 模式 | 深度 · Diátaxis | 摘要 |
| :--- | :--- | :--- |
| [多工具投递路径、Hook 等待预算与常见边界](wiki/patterns/multi-tool-delivery-and-hook-boundaries.md) | `l2` · `reference` | 规则全局生效差异、worktree 双路径交付、`claudemd/` vs `agentsmd/` 与 Codex 上下文限流。 |
| [锁文件、诊断修复与安全卸载排坑](wiki/patterns/lock-uninstall-and-troubleshooting.md) | `l2` · `howto` | PID 死锁回收 vs 文件系统报错、安全卸载红线、`--release` 强释与跨团队切换。 |
| [执行态 TeamWiki 与规范态 OKF 知识卷的事实边界](wiki/patterns/teamai-vs-okf-vault-boundaries.md) | `l2` · `explanation` | 划定 `teamai-cli` 与 OKF v0.3 知识卷单一权威边界与联邦复用模式，避免双脑冲突。 |

---

## 🔬 顶层综合与决策（`wiki/synthesis/`）

| 综合文档 | 深度 · Diátaxis | 核心发现 |
| :--- | :--- | :--- |
| [TeamAI 架构全景综合与开放论题审计](wiki/synthesis/teamai-architecture-synthesis.md) | `l3` · `explanation` | 全景 Mermaid 架构图、历史设计稿 vs v0.22.0 演进审计与 3 条开放论题首轮验证。 |
| [TeamAI 组织提效量化与多角色基线建立指南](wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md) | `l2` · `explanation` | 三层归因漏斗、三轨基线建立打法、产/研/测角色指标矩阵与 6 项工程统计防线。 |
| [TeamAI 权限治理与安全边界](wiki/synthesis/teamai-permissions-and-security-boundaries.md) | `l2` · `explanation` | 五层权限治理模型：Git 委托授权、`members.yaml`、`invoke` 控制、凭据/只读隔离与诚实安全边界。 |
| [TeamWiki 实操速查与 Google Knowledge Compiler Wiki 全维度对比](wiki/synthesis/teamwiki-usage-and-kc-comparison.md) | `l2` · `reference` | TeamWiki 目录契约、四阶段 CLI 实操速查、排坑红线及与 Google KC OKF v0.3 Wiki 七维对比与协同方案。 |

---

## 🧭 运维与治理台账

- [人类学习门户 (L1→L2→L3)](README.md) · [战略锚点 (purpose.md)](purpose.md) · [Vault 契约 (GEMINI.md)](GEMINI.md) · [Wiki 子索引](wiki/index.md) · [技能演进台账 (skill-impact.md)](wiki/skill-impact.md) · [审计日志 (log.md)](log.md)
