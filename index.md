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
| [Benchmark、Dashboard、用量上报与评分器指南摘要（总览导览）](wiki/sources/teamai-measurement-guides-summary.md) | `l2` · `reference` | 四篇量化指南（`benchmarks`、`dashboard`、`reporting`、`scorers`）的总览路由与逐篇精编译导览入口。 |
| [Benchmarks 指南精编译（SUITE/Task Schema、统计回归与 CI 契约）](wiki/sources/teamai-guide-benchmarks-digest.md) | `l2` · `reference` | `benchmarks.md`（1,336 行）逐行精编译：SUITE/Task 完整 Schema、`teamai-correctness.md`、8 扣留变量、成本估算与 3 条回归配对规则。 |
| [Scorers 指南精编译（评分器契约、三阶段预判、策略收敛与隔离矩阵）](wiki/sources/teamai-guide-scorers-digest.md) | `l2` · `reference` | `scorers.md`（995 行）逐行精编译：`deliver: pr` 三阶段预判、`scoring.yaml` 与 `batch` 陷阱、`--drain` 6 步与 9 覆写拒收码。 |
| [Dashboard 指南精编译（多页签视图、API、资源分层与会话同步迁移）](wiki/sources/teamai-guide-dashboard-digest.md) | `l2` · `reference` | `dashboard.md`（558 行）逐行精编译：3 组侧栏 IA、3 个 JSON API、`requests.jsonl` Schema、13+ 平台会话迁移与 10 秒串行锁。 |
| [Reporting 指南精编译（使用统计上报、周报、运行模式与会话产出契约）](wiki/sources/teamai-guide-reporting-digest.md) | `l2` · `reference` | `reporting.md`（129 行）逐行精编译：三层开关、`teamai digest` 周报、`outcomes` 4 类判定去重与 4 种技能调用识别文法。 |
| [Sandbox 运行时指南精编译（隔离容器、凭据边界与 CI 基准沙箱）](wiki/sources/teamai-guide-runtime-sandbox-digest.md) | `l2` · `reference` | `runtime-sandbox.md`（675 行）逐行精编译：6 大 Provider 隔离级别、预热镜像、8 个限制、localhost 改写与 18 项错误码。 |
| [Workflow 基础指南精编译（声明式编排、运行模式、默认工作流与跨机交接）](wiki/sources/teamai-guide-workflow-digest.md) | `l2` · `reference` | `workflow.md`（1,534 行）逐行精编译：YAML 全 Schema、5 种 `workspace`、审批与 7 级工具解析、21 默认工作流与跨机交接。 |
| [Workflow 进阶指南精编译（隔离运行、限制契约、finally 关卡与自定义驱动）](wiki/sources/teamai-guide-workflow-advanced-digest.md) | `l3` · `reference` | `workflow-advanced.md`（2,170 行）逐行精编译：并行/`for_each`/循环/`finally`、`clone`/`role`/`isolated_run`、`--prepare` 与 `fleet`。 |
| [Sharing 指南精编译（模型别名、会话发布策略、凭据与共享资产契约）](wiki/sources/teamai-guide-sharing-digest.md) | `l2` · `reference` | `sharing.md`（848 行）逐行精编译：`models/aliases.yaml`、`sessions.publish`、Env 按目录加载、Hooks/MCP 分发与 12 保留标记名。 |
| [Reference 配置参考精编译（成员设置、环境变量、优先级与本地目录契约）](wiki/sources/teamai-guide-reference-digest.md) | `l2` · `reference` | `reference.md`（462 行）逐行精编译：5 级成员设置解析、14 项成员键、`tools/` 实例校验、20+ 工具环境变量与 `~/.teamai` 布局。 |
| [Distribution 分发机制指南精编译（作用域、版本固定、团队脚本与角色交集）](wiki/sources/teamai-guide-distribution-digest.md) | `l2` · `reference` | `distribution.md`（387 行）逐行精编译：`--team-ref`、多仓 3 层扫仓、`claudemd`/`agentsmd`、5 团队脚本与 `namespaceMerge: intersect`。 |
| [Self-Improvement 指南精编译（失败筛选、回归 PR 证明与拒绝原因矩阵）](wiki/sources/teamai-guide-self-improvement-digest.md) | `l2` · `reference` | `self-improvement.md`（300 行）逐行精编译：回归 PR 证据、30 天 `digest --json`、3 文件 CI `jq -e` 门禁与 6 类 `refused` 矩阵。 |
| [Git Providers 平台适配指南精编译（7 大 Provider、认证、URL 路由与企业自托管）](wiki/sources/teamai-guide-providers-digest.md) | `l2` · `reference` | `providers.md`（311 行）逐行精编译：7 类 Provider URL 自动检测、Token/CLI 认证链、非交互失败护栏、网关前缀与命名空间差异。 |
| [Windows 钩子与长路径指南精编译（Git Bash 派发、变量引号与 core.longpaths）](wiki/sources/teamai-guide-windows-digest.md) | `l2` · `reference` | `windows.md`（51 行）逐行精编译：Git Bash 绝对路径（非 WSL）、`TEAMAI_HOOK_DIR` 正斜杠引号、进程级 `core.longpaths` 与失灵排查。 |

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
| [执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界](wiki/patterns/teamai-vs-okf-vault-boundaries.md) | `l2` · `explanation` | 划定 Agent-First 受众定位、7 维对比、三层算法归属与单一权威边界，避免双脑冲突。 |

---

## 🔬 顶层综合与决策（`wiki/synthesis/`）

| 综合文档 | 深度 · Diátaxis | 核心发现 |
| :--- | :--- | :--- |
| [TeamAI 架构全景综合与开放论题审计](wiki/synthesis/teamai-architecture-synthesis.md) | `l3` · `explanation` | 全景 Mermaid 架构图、历史设计稿 vs v0.22.0 演进审计与 3 条开放论题首轮验证。 |
| [TeamAI 组织提效量化与多角色基线建立指南](wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md) | `l2` · `explanation` | 三层归因漏斗、三轨基线建立打法、产/研/测角色矩阵、6 项工程防线、研/测首轮试点 Top 3 及 §8 工程护栏与最小可拷贝配置包。 |
| [TeamAI 权限治理与安全边界](wiki/synthesis/teamai-permissions-and-security-boundaries.md) | `l2` · `explanation` | 五层权限治理模型：Git 委托授权、`members.yaml`、`invoke` 控制、凭据/只读隔离与诚实安全边界。 |
| [TeamWiki 全生命周期实操与 CLI 速查指南](wiki/synthesis/teamwiki-usage-and-cli-reference.md) | `l2` · `reference` | TeamWiki Layer 2 目录契约、图谱边语义、四阶段 CLI 实操速查与常见排坑护栏。 |

---

## 🧭 运维与治理台账

- [人类学习门户 (L1→L2→L3)](README.md) · [战略锚点 (purpose.md)](purpose.md) · [Vault 契约 (GEMINI.md)](GEMINI.md) · [Wiki 子索引](wiki/index.md) · [技能演进台账 (skill-impact.md)](wiki/skill-impact.md) · [审计日志 (log.md)](log.md)
