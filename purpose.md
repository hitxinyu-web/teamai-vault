---
title: "Vault 战略锚点与目的论 (teamai-vault)"
type: meta
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - meta/teleology
  - strategy/architecture
  - tool/teamai-cli
  - standard/okf
status: stable
---

# 🎯 Vault 战略锚点与目的论（`teamai-vault`）

本文件作为 **Layer 0 战略锚点（Teleology Anchor）**，供 Agent 在执行 `/ingest`、`/vault-query` 与 `/wikiskill` 时对齐上下文与演进边界。

## 📦 资产卷定位与净室边界

- **定位**：**Tencent `teamai-cli` (`v0.22.0`) × Open Knowledge Format (`OKF v0.3`) 公开纯净室知识卷**——使用 Google Knowledge Compiler 将开源项目 `Tencent/teamai-cli` 的三层能力体系、分发机制、Git 原生记忆、工作流/评分器/自改进闭环、多工具适配矩阵与步骤运行时协议编译为可验证、可联邦复用的知识图谱。
- **人机双消费面设计**：底层单一权威 `wiki/` 图谱同时服务于 **AI Agent**（经 `index.md`、`purpose.md`、纯内存 BM25 `vault-query` 与 `x-kc-*` 边）和 **人类学习者**（经 `README.md` L1→L2→L3 路线图、`depth/*` × `diataxis/*` 双标签与 3D WebGL 图谱）。
- **可见性与净室红线**：100% 公开净室开源知识（`Apache-2.0`），零私有组织信息、零企业内部域名、零本机绝对路径、零密钥凭证。所有 `raw/` 原件严格来自公开开源仓库 `Tencent/teamai-cli`。

## 🏢 活跃项目与推进方向（Active Projects）
| 项目 / 方向 | 负责人 | 战略焦点 | 目标架构 |
| :--- | :--- | :--- | :--- |
| **TeamAI 公开知识编译** | 开源维护者 | 将 `teamai-cli v0.22.0` 庞大文档与设计稿编译为人机双友好 OKF v0.3 知识包 | OKF v0.3 · RFC 3986 相对 `.md` 链接 · `x-kc-*` 认识论边 |
| **联邦参考模式中心** | 社区 / 下游卷 | 为引入 `teamai-cli` 的下游私有业务卷提供零泄露的 `--patterns-path` 联邦检索参考仓 | `$OKF_PATTERNS_PATH` · Fail-Closed DLP · GitHub Pages 3D 图谱 |

## 🏛 核心架构支柱（Core Architectural Pillars）
1. **三层能力正交解耦**：清晰刻画 **Team Execution（团队执行）**、**Team Context（团队上下文）** 与 **Team Improvement（团队改进）** 三层边界与数据流转（主干保护 + PR 评审 vs. 孤儿分支 `teamai-reports` / `teamai-learnings`）。
2. **Git 原生与零外置基建**：忠实记录 `teamai-cli` 用 Git 仓库 + 本地 `Intl.Segmenter` BM25 索引 + 按用户分片 YAML 投票实现无数据库团队记忆的工程哲学。
3. **诚实边界与多工具实证**：如实区分 20+ 种 AI 工具的真实支持水位（`v` 实测 / `s` 源码 / `d` 文档 / `t` 内部代码）、Beta 能力边界与历史设计稿和现行实现之间的演进差异。

## 🔬 开放可证伪论题（Open Investigative Theses）
- **Thesis 1（大型 CLI 文档压缩效用）**：编译后的 `teamai-vault` 通过 `vault-query` 与 L1→L3 路线图，能否比直接翻阅上游 50+ 篇中英文文档与设计稿更快、更准地回答部署、分层分发、Recall 与自改进排坑问题？
- **Thesis 2（执行态 TeamWiki 与规范态 OKF 边界）**：`teamai-cli` 内置的 Git 原生记忆（`learnings/` + `teamwiki/` + `votes/`）与 OKF v0.3 知识卷在"执行态经验捕获"和"规范态长程编译"上的分工边界能否清晰界定，避免双脑冲突？
- **Thesis 3（跨卷联邦零基建复用）**：通过三重门禁（`vault-lint --strict` + 上游 `validate.py` + `sanitize_check --strict`）后，本卷能否零改造直接作为下游私有卷的 `--patterns-path` 参与 `--federated` 检索？
