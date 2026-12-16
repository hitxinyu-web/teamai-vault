---
title: "执行态 TeamWiki 与规范态 OKF 知识卷的事实边界"
type: pattern
description: "清晰界定 teamai-cli（TeamWiki / Learnings）与 OKF v0.3 Knowledge Compiler Vault 的职责分工、单向流转与联邦协同模式，避免双脑冲突。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - standard/okf
  - pattern/architecture-boundary
  - depth/l2-operations
  - diataxis/explanation
status: stable
sources:
  - id: teamai-knowledge
    resource: "/raw/teamai-guide-knowledge.md"
    title: "TeamAI Team Context Guide (zh-CN)"
  - id: teamai-overview
    resource: "/raw/teamai-product-overview.md"
    title: "TeamAI Product Overview (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T06:15:00Z" }
aliases:
  - "TeamWiki vs OKF Vault"
x-kc-complements:
  - "/wiki/concepts/git-native-memory-and-recall.md"
  - "/wiki/synthesis/teamai-architecture-synthesis.md"
---

# 🛠️ 执行态 TeamWiki 与规范态 OKF 知识卷的事实边界

## TL;DR
- **双脑冲突根因**：当组织同时引入 `teamai-cli`（内置 `learnings/` + `teamwiki/`）与 OKF v0.3 Knowledge Compiler 知识卷时，若不按"事实类别"划定单一权威维护权，同一套架构决策或踩坑记录会在两处分叉漂移。
- **正交分工原则**：`teamai-cli` 管**高频执行态资产**（Skills/Rules/Hooks/MCP 分发、会话摩擦捕获的短周期 `learnings/`、源码自动提取的 `teamwiki/evidence/code/` 与 Scorers/Benchmarks）；OKF 知识卷管**低频规范态长程编译资产**（多源异构文档编译、跨概念认识论图谱 `x-kc-*`、单调信任人审盖章与全局 `vault-correct` 事实扫改）。[^teamai-knowledge][^teamai-overview]
- **联邦消费而非复制正文**：本公开净室卷（`teamai-vault`）可直接通过 `--patterns-path` 挂载给下游私有 OKF 知识卷做零基建联邦检索，同时将成熟沉淀通过 PR 投影为 `teamai` 团队仓库的 `docs/` 或 `rules/`。

## 适用场景
- 研发组织同时推进 **Agent 执行平台（`teamai-cli`）** 与 **组织知识编译体系（OKF v0.3 / Knowledge Compiler）**，需要制定清晰的单一权威（Single Source of Truth）边界。
- 需要把开源工具（如 `teamai-cli`）的公开最佳实践以零泄露方式复用到私有业务知识卷。

## 症状/参数速查矩阵

| 维度 | `teamai-cli`（执行态 / Team Context） | OKF v0.3 Vault（规范态 / Knowledge Compiler） |
| :--- | :--- | :--- |
| **核心抽象** | Agent Harness 分发 + 团队短期记忆飞轮 | 不可变 `raw/` + 结构化编译 `wiki/` 知识图谱 |
| **典型承载事实** | `skills/`、`rules/`、`hooks/`、`mcp/`、会话 `learnings/`、代码结构 `teamwiki/`、评分/回归集 | 战略规划、跨文档架构决策、实体主档、多源综合 `synthesis/`、可审计信任分层 |
| **写入与治理机制** | 孤儿分支 `teamai-learnings` 低摩擦写入 → 采纳投票晋升 PR | `raw/` 不可变归档 → `/ingest` 编译 → `vault-lint --strict` + 人工 `--approve-human` 盖章 |
| **检索与关系模型** | 本地 `Intl.Segmenter` BM25 + 4 类 `related:` 边（`MAPS_TO`/`REFERENCES`/`SUPERSEDES`/`CONFLICTS_WITH`） | 纯内存 Okapi BM25 + 1-hop `x-kc-*` 认识论边（`corroborates`/`complements`/`extends`/`contradicts`/`supersedes`） |
| **跨库复用方式** | `teamai.yaml` `packages` / Role & Project Namespace | `vault-query --federated --patterns-path ./teamai-vault` 联邦检索 |

## 预防不变量
1. **按事实类别划分单一权威（不双向手工复制）**：执行态技能/规则/代码图谱的权威在 `teamai` 团队仓库；长程概念、架构综合与人审权威结论在 OKF 知识卷。另一侧只放只读引用或单向投影。
2. **公开净室与私有业务物理隔离**：`teamai-vault` 严格保持 100% 公开开源知识（通过 `sanitize_check --strict` 门禁），私有团队的 `manifest/roles.yaml`、`projects.yaml` 与内部服务名绝不进入本卷。
3. **晋升闭环衔接**：`teamai-cli` 捕获的高频 `learnings/` 达到晋升阈值（置信度 `>=0.90`）后，可同步提炼为 `teamai` 团队 `rules/`/`skills/`，其背后沉淀的通用架构模式再归档入 OKF 知识卷 `wiki/patterns/`。[^teamai-knowledge]

## 关联知识节点

- 核心概念：[Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](../synthesis/teamai-architecture-synthesis.md) · [TeamWiki 实操速查与 Google Knowledge Compiler Wiki 全维度对比](../synthesis/teamwiki-usage-and-kc-comparison.md)

[^teamai-knowledge]: TeamAI Team Context Guide (`raw/teamai-guide-knowledge.md`).
[^teamai-overview]: TeamAI Product Overview (`raw/teamai-product-overview.md`).
