---
title: "TeamWiki 全生命周期实操与 CLI 速查指南"
type: synthesis
description: "系统梳理 teamai-cli v0.22.0 TeamWiki 的 Layer 2 定位、目录契约、图谱边语义、四阶段全生命周期 CLI 实操速查（import / codebase / recall / ci extract-mr / dashboard）与常见排坑约束。"
created: "2026-12-16"
updated: "2026-12-16"
tags:
  - tool/teamai-cli
  - standard/okf
  - architecture/memory
  - architecture/synthesis
  - depth/l2-operations
  - diataxis/reference
status: stable
sources:
  - id: teamai-knowledge
    resource: "/raw/teamai-guide-knowledge.md"
    title: "TeamAI Knowledge & Team Context Guide (zh-CN)"
  - id: teamai-overview
    resource: "/raw/teamai-product-overview.md"
    title: "TeamAI Product Overview (zh-CN)"
  - id: teamai-readme
    resource: "/raw/teamai-README.zh-CN.md"
    title: "TeamAI CLI README (zh-CN)"
  - id: design-git-native-memory
    resource: "/raw/teamai-design-git-native-memory.md"
    title: "Git-Native Memory System Design"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T10:05:00Z" }
aliases:
  - "TeamWiki Usage & CLI Reference"
  - "TeamWiki 实操速查"
x-kc-extends:
  - "/wiki/concepts/git-native-memory-and-recall.md"
  - "/wiki/patterns/teamai-vs-okf-vault-boundaries.md"
x-kc-complements:
  - "/wiki/concepts/three-layer-teamai-architecture.md"
  - "/wiki/synthesis/teamai-architecture-synthesis.md"
---

# 🔬 TeamWiki 全生命周期实操与 CLI 速查指南

## TL;DR
- **TeamWiki 定位**：TeamWiki 是 `teamai-cli v0.22.0` **Layer 2（Team Context，beta）** 的代码知识图谱目录（`<团队仓库>/teamwiki/`），存放在团队仓库保护主干中，与 `learnings/`、`docs/` 一起由 `teamai recall` 联合检索。[^teamai-knowledge][^teamai-overview]
- **四阶段 CLI 闭环**：全生命周期由 `teamai import`（导入源码骨架 + AI 深度加工）→ `teamai codebase`（检查 / 补全 / 对齐 / 体检）→ `teamai recall enable && teamai pull && teamai recall`（本机增量 BM25 建索引与检索）→ `teamai ci extract-mr --mode write`（MR 合入后 CI 增量同步）构成。[^teamai-knowledge]
- **关键运维护栏**：同一 `teamwiki/` 目标目录有并发导入互斥锁（暂停待 `resume` 的运行仍持锁）；`TEAMAI_RECALL_DISABLED=1` 会在 `pull` 时删除同作用域所有 shell 共用的 recall 文件；`Source freshness: current` 与 Recall 置信度（`0–1`）均**不**代表知识内容本身正确。[^teamai-knowledge]
- **受众定位与 OKF 边界分工**：TeamWiki 的受众定位（`Agent-First` vs. `Human × Agent Co-Native`）、与 Google Knowledge Compiler (OKF v0.3) Wiki 的 7 维机制对比、三层算法迭代分工及防双脑冲突不变量，统一收口于 [执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界](../patterns/teamai-vs-okf-vault-boundaries.md)。

## 全景架构图（Mermaid）

```mermaid
flowchart TB
    S1["业务源码仓 / 已合入 MR"] -->|"teamai import / ci extract-mr"| S2["团队仓库保护主干<br/>teamwiki/evidence/code/<slug>/"]
    S2 -->|"teamai codebase<br/>--deep-enrich / --reconcile / --lint"| S3["组件设计文档 · 架构总览<br/>代码图谱边 + MAPS_TO 候选"]
    S3 -->|"teamai pull<br/>增量重建本地 search-index.json"| S4["teamai recall / teamai-recall 子 Agent<br/>Related: 双向关系 + Source freshness"]
    S4 -.->|"会话采纳 / 摩擦沉淀"| LRN["孤儿分支 teamai-learnings<br/>learnings/ + votes/<user>.yaml"]
    LRN -.->|"置信度 >= 0.90 晋升规则/模式"| OKF["OKF v0.3 知识卷（规范态与长程边界）<br/>见 teamai-vs-okf-vault-boundaries.md"]
```

## 跨域对照与边界审计

### 1. TeamWiki 定位、目录契约与图谱语义

- **所属层级与目录布局**：
  - 在 `teamai-cli` 的三层体系（Team Execution / Team Context / Team Improvement）中，TeamWiki 归属于 **Team Context（beta）**。[^teamai-readme][^teamai-overview]
  - `teamai import` 将所有来源统一写入团队仓库下的 `<团队仓库>/teamwiki/evidence/code/<slug>/`；**业务源码目录本身不会生成 `teamwiki/`**。[^teamai-knowledge]
  - 团队也可在 `teamwiki/product/` 手工维护产品页面；运行 `teamai codebase --reconcile` 时会保留 `teamwiki/product/` 原样不覆盖。[^teamai-knowledge]
- **所在 Git 分支**：与写入孤儿分支 `teamai-learnings` 的短周期经验及写入 `teamai-reports` 的遥测统计不同，`teamwiki/` 存放在团队仓库的**保护主干分支**，接受常规 PR/MR 评审治理。
- **关系边语义与方向约束**：
  - **代码图自动边**：`DEPENDS_ON`、`CONTAINS`、`IMPLEMENTS` 仅在代码图谱内自动生成，**不能**在规则或文档 frontmatter 中声明。[^teamai-knowledge]
  - **资源声明边**：外部规则、文档或 learning 可通过 frontmatter `related: { MAPS_TO: ... }` 或规则的 `paths:` glob 指向 `teamwiki` 页面（`paths:` glob 仅在**唯一匹配一个代码页**时自动派生 `→ MAPS_TO` / `← MAPS_TO`，匹配多个页面因歧义不产生关系）。`teamwiki` 页面与 `skill` 只能作被指向目标，不能主动声明 `related:`。[^teamai-knowledge]
- **`Source freshness:` 四态语义**：`teamai recall` 返回代码库命中时附带 `Source freshness:` 行——`current`（与上次扫描一致）、`stale`（源码已变更）、`missing`（文件已删除）、`unknown`（无法匹配）。**注意：`current` 仅代表源码未变，不代表文档描述本身正确。**[^teamai-knowledge]

---

### 2. TeamWiki 全生命周期 CLI 实操速查

#### 阶段 A：导入源码生成 TeamWiki（`teamai import`）
底层运行默认工作流 `teamai-import-from-repo`：先在不调用 AI 的情况下提取代码骨架，再由本机 AI 工具描述模块并写出深度文档，最后整批只重建并发布一次索引。[^teamai-knowledge]

```bash
# 1. 本地源码目录导入 / 增量更新 / 调整单仓文件上限（默认 200，关键文件优先）
teamai import --dir /path/to/project
teamai import --dir /path/to/project --incremental
teamai import --dir /path/to/project --max-files 1000

# 2. 远端仓库 / 组织 / 清单批量导入（--from-repo-list 默认并发 3）
teamai import --from-repo https://github.com/org/repo --incremental
teamai import --from-org myorg
teamai import --from-repo-list repos.yaml --concurrency 3

# 3. 无 AI 工具环境：仅做结构提取并退出 0
teamai import --from-repo https://github.com/org/repo --skip-enrich

# 4. 尚未初始化团队仓库：输出到本地目录 <dir>/teamwiki/
teamai import --dir ./orders-api --output ./wiki
```

- **`slug` 命名规则**：远端仓库（`--from-repo`、`--from-mr`、`teamai ci extract-mr`）统一为 `<provider>__<owner>__<repo>`；本地 `--dir` 在 `origin` 指向对应远端时沿用该格式，否则使用仓库/目录名，并在无 `origin` 同名冲突时追加 `-<hash8>` 避免覆盖。[^teamai-knowledge]

#### 阶段 B：检查、补全加工与图谱对齐（`teamai codebase`）
> 旧命令 `teamai codebase --extract` 已移除，统一改用 `teamai import --dir`。[^teamai-knowledge]

```bash
teamai codebase --status                        # 查看已导入代码库状态
teamai codebase --deep-enrich --project <slug>  # 补写缺失的组件设计文档、架构总览与序列图
teamai codebase --lint                          # 校验 teamwiki 完整性
teamai codebase --reconcile                     # 对齐并提交推送图谱更新（保留 teamwiki/product/）
teamai codebase --reconcile --dry-run           # 不写盘，输出规则/文档 → teamwiki 的 MAPS_TO 候选
```

- `--deep-enrich` 底层运行 `teamai-codebase-deep-enrich`（每批 5 个组件生成设计文档，再生成架构总览与序列图）。若个别组件 AI 调用失败，其余产物保留且命令以 `1` 退出，可按输出提示执行 `teamai workflow retry <run> '<step>'` 后 `teamai workflow resume <run>`，或直接重跑补齐。[^teamai-knowledge]
- `--reconcile --dry-run` 给出的 `MAPS_TO` 候选需人工复制到对应规则/文档的 frontmatter `related:` 中并走普通 PR 合入（`teamai review --branch` 会检查）。[^teamai-knowledge]

#### 阶段 C：启用 Recall、本机建索引与检索（`teamai pull` / `teamai recall`）
`recall` **默认关闭**；开启后每次 `teamai pull` 会在本机增量重建 `search-index.json`（永不入 Git，复用未变文件的解析与 `Intl.Segmenter` 分词结果）。[^teamai-knowledge][^design-git-native-memory]

```bash
# 开启方式一：本机命令开启；方式二：teamai.yaml 中配置 sharing.recall.enabled: true
teamai recall enable
teamai recall status
teamai pull

# 联合检索 learnings/、teamwiki/ 与团队 docs/
teamai recall "API 超时"
teamai recall --check "API 超时"   # 仅输出 RELEVANT 或 NOT_RELEVANT
```

```yaml
# manifest/projects.yaml：仅向指定项目暴露特定代码库 wiki（值为提取 slug）
projects:
  - id: svc-a
    resources:
      wiki: [svc-a]
```

```yaml
# 规则 / 文档 / learning frontmatter：显式关联 teamwiki 页面
related:
  MAPS_TO: teamwiki/evidence/code/pay/modules/ledger-receipts.md
  REFERENCES: [docs/payments-overview.md, skills/release]
```

#### 阶段 D：CI 合入后自动增量同步 & 健康看板

```bash
# 合入后的源码 checkout 中执行（须带 fetch-depth: 2，且 --team-repo 克隆在源码目录之外）
teamai ci extract-mr --url "$MR_URL" --mode write --team-repo ../team-repo --individual-comments

# 启动本地知识库健康看板（访问 http://localhost:3721/kb-report）
teamai dashboard
```

#### 关键约束与排坑速查
1. **并发导入互斥锁**：同一 `teamwiki/` 目录同时只允许一个导入写入；中途暂停可 `resume` 的导入会**持续持锁**，再次导入会被拒绝并提示执行 `teamai workflow resume <run>` 或 `teamai workflow cancel <run>`。[^teamai-knowledge]
2. **`TEAMAI_RECALL_DISABLED=1` 的跨 shell 副作用**：该环境变量会作用于同一作用域内所有 shell 共用的文件——在设置了该变量的 shell 中执行 `teamai pull`，会删除整个作用域的 recall agent 与规则；在未设该变量的 shell 中再次 `pull` 才会装回。[^teamai-knowledge]
3. **置信度语义误区**：Recall 排序置信度是 `0–1` 的**活跃度与采纳分**，并非知识事实正确性的概率保证（正反馈与召回比值封顶为 1，防止刷票突破 30% 权重上限）。[^teamai-knowledge]

---

### 3. 与 OKF / Google KC 知识卷的分工入口（避免重复正文）

为遵循单一权威原则、避免两处维护对比与边界正文，以下内容统一收口于工程模式 **[执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界](../patterns/teamai-vs-okf-vault-boundaries.md)**：

- **受众定位**：TeamWiki 属于 `Agent-First`（产品定义、分发注入、压缩输出与采纳评分均面向 Agent，人类侧重边界治理与导览），区别于传统 `Human-First` 团队 Wiki 与 `Human × Agent Co-Native` 的 OKF v0.3 知识卷。
- **7 维机制对比与协同闭环**：涵盖输入源、4-Layer 溯源、`x-kc-*` vs `related:` 边语义、无状态 BM25 vs 本地 `search-index.json`、单调信任与晋升/联邦流转。
- **核心算法与架构迭代三层归属（实践建议）**：源码仓（RFC + Eval 基线）→ OKF 知识卷（跨版本决策账本）→ TeamWiki（MR 后自动跟码与高置信防坑规则）。

## 开放论题验证

1. **对 [purpose.md](../../purpose.md) Thesis 1 的验证**：将分散在指南与设计稿中的 `teamai import`、`teamai codebase`、`teamai recall`、`teamai ci extract-mr` 与常见排坑收束为单页全生命周期 CLI 速查，显著降低人类工程师与 Agent 检索 TeamWiki 操作细节的上下文成本。
2. **对 [purpose.md](../../purpose.md) Thesis 2 的验证**：本文聚焦执行态 CLI 实操与目录契约，并将受众定位、7 维对比及三层单一权威边界统一导流至 [teamai-vs-okf-vault-boundaries.md](../patterns/teamai-vs-okf-vault-boundaries.md)，在卷内自身首先消除双份正文漂移。
3. **对 [purpose.md](../../purpose.md) Thesis 3 的验证**：本文 100% 依据公开开源原件整理，无任何私有路径、内部域名或组织标识，可直接作为下游业务卷通过 `--federated` 检索的 TeamWiki 实操参考。

## 关联知识节点

- 核心概念：[Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 工程模式：[执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界](../patterns/teamai-vs-okf-vault-boundaries.md)
- 源摘要：[TeamAI CLI README、产品概览与 package.json 摘要](../sources/teamai-readme-and-overview.md) · [Git 原生记忆与团队智能平台历史设计稿摘要](../sources/teamai-memory-and-intelligence-designs.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](teamai-architecture-synthesis.md)

[^teamai-knowledge]: TeamAI Team Context Guide (`raw/teamai-guide-knowledge.md`).
[^teamai-overview]: TeamAI Product Overview (`raw/teamai-product-overview.md`).
[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^design-git-native-memory]: Git-Native Memory System Design (`raw/teamai-design-git-native-memory.md`).
