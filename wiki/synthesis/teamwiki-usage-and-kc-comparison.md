---
title: "TeamWiki 实操速查与 Google Knowledge Compiler Wiki 全维度对比"
type: synthesis
description: "系统梳理 teamai-cli v0.22.0 TeamWiki 的定位、目录契约、全生命周期 CLI 实操速查与排坑约束，并与 Google Knowledge Compiler 编译出的 OKF v0.3 Wiki 进行全维度对比与协同分工设计。"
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
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-16T09:25:00Z" }
aliases:
  - "TeamWiki Usage & KC Comparison"
  - "TeamWiki vs Google KC Wiki"
x-kc-extends:
  - "/wiki/concepts/git-native-memory-and-recall.md"
  - "/wiki/patterns/teamai-vs-okf-vault-boundaries.md"
x-kc-complements:
  - "/wiki/concepts/three-layer-teamai-architecture.md"
  - "/wiki/synthesis/teamai-architecture-synthesis.md"
---

# 🔬 TeamWiki 实操速查与 Google Knowledge Compiler Wiki 全维度对比

## TL;DR
- **TeamWiki 定位**：TeamWiki 是 `teamai-cli v0.22.0` **Layer 2（Team Context，beta）** 的代码知识图谱目录（`<团队仓库>/teamwiki/`），存放在团队仓库保护主干中，与 `learnings/`、`docs/` 一起由 `teamai recall` 联合检索。[^teamai-knowledge][^teamai-overview]
- **四阶段 CLI 闭环**：全生命周期由 `teamai import`（导入源码骨架 + AI 深度加工）→ `teamai codebase`（检查 / 补全 / 对齐 / 体检）→ `teamai recall enable && teamai pull && teamai recall`（本机增量 BM25 建索引与检索）→ `teamai ci extract-mr --mode write`（MR 合入后 CI 增量同步）构成。[^teamai-knowledge]
- **与 Google KC Wiki 的本质差异**：TeamWiki 是面向代码仓与编码现场的**执行态代码地图**（围绕源码新鲜度与召回采纳率运转）；Google Knowledge Compiler (v1.4.3) 编译出的 OKF v0.3 Wiki 是面向组织长程认知的**规范态权威知识编译器**（围绕不可变 `raw/`、认识论边 `x-kc-*`、单调人工信任与全局三态扫改运转）。[^teamai-knowledge][^design-git-native-memory]
- **单一权威协同原则**：组织同时使用时应按事实类别划定单一权威（代码结构与高频执行资产归 `teamai` 仓库，跨源架构与人审结论归 OKF 知识卷），通过高置信度 `learnings/` 晋升投影与 `--patterns-path` 联邦检索协同，彻底避免双脑冲突。

## 全景架构图（Mermaid）

```mermaid
flowchart TB
    subgraph TA["TeamAI 执行态闭环 (teamwiki/)"]
        S1["业务源码仓 / 已合入 MR"] -->|"teamai import / ci extract-mr"| S2["团队仓库主干<br/>teamwiki/evidence/code/<slug>/"]
        S2 -->|"teamai codebase<br/>--deep-enrich / --reconcile / --lint"| S3["组件设计文档 · 架构总览<br/>代码图谱边 + MAPS_TO 候选"]
        S3 -->|"teamai pull<br/>增量重建本地 search-index.json"| S4["teamai recall / teamai-recall 子 Agent<br/>Related: 双向关系 + Source freshness"]
        S4 -.->|"会话采纳 / 摩擦沉淀"| LRN["孤儿分支 teamai-learnings<br/>learnings/ + votes/<user>.yaml"]
    end

    subgraph KC["Google KC 规范态闭环 (OKF v0.3 Vault)"]
        K1["多源异构原件<br/>PPTX · PDF · DOCX · 规范 · 转录"] -->|"只增不改"| K2["Layer 1: raw/<br/>不可变原件 + SHA-256 溯源"]
        K2 -->|"/ingest 两阶段编译"| K3["Layer 2: wiki/<br/>x-kc-* 认识论图谱"]
        K3 -->|"vault-lint --approve-human / vault-correct"| K4["单调信任主档 + 三态 CAS 扫改"]
        K4 -->|"纯内存 Okapi BM25 + --expand-hops 1"| K5["vault-query --federated<br/>3D WebGL 图谱 / 可选 MCP"]
    end

    LRN -.->|"置信度 >= 0.90 晋升规则/模式"| K3
    K5 -.->|"--patterns-path 净室联邦复用"| S1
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

### 3. TeamWiki vs. Google Knowledge Compiler (KC) 编译 Wiki 全维度对比

| 对比维度 | TeamAI `teamwiki/`（执行态代码知识图谱） | Google KC 编译出的 OKF v0.3 Wiki（规范态知识卷） |
| :--- | :--- | :--- |
| **定位与核心抽象** | **高频执行态上下文**：Agent Harness 的配套代码知识库，服务编码现场快速理解模块与架构 | **低频规范态长程编译图谱**：将多源异构资料编译为可审计、厂商无关、人机双友好的权威知识包 |
| **主要输入源** | 业务源码仓库（`--dir`/`--from-repo`/`--from-org`）、MR 增量变更与配套 `learnings/` | 任意多源异构证据：PPTX/DOCX/PDF/XLSX、网页、会议转录、工程规范、代码仓文档等 |
| **分层与溯源架构** | 团队 Git 仓库下 `teamwiki/evidence/code/<slug>/` + `teamwiki/product/`（与 Harness 同库） | 严格 **4-Layer 编译栈**：Layer 0 `purpose.md` → Layer 1 不可变 `raw/`（SHA-256 溯源）→ Layer 2 `wiki/` → Layer 3 `index.md` / `log.md` / `GEMINI.md` |
| **关系图谱模型** | **代码与工程资源边**：代码自动边 `DEPENDS_ON` / `CONTAINS` / `IMPLEMENTS` + 资源边 `MAPS_TO` / `REFERENCES` / `SUPERSEDES` / `CONFLICTS_WITH` | **认识论语义边（OKF `x-kc-*`）**：`corroborates`（印证）、`complements`（互补）、`extends`（扩展）、`contradicts`（显式矛盾）、`supersedes`（替代） |
| **检索引擎与索引产物** | 本机落盘 `search-index.json`（不入 Git，`teamai pull` 增量重建，`Intl.Segmenter` BM25）+ 采纳投票置信度加权 | **纯内存无状态** stdlib Okapi BM25（零 `.sqlite` / 零落盘索引文件），支持 `--expand-hops 1` 沿 `x-kc-*` 展开 1 跳 |
| **信任与纠偏机制** | **活跃度/采纳反馈驱动**：`votes/<user>.yaml` 双重采纳置信度 + `maintenance` 归档与 `promote` 晋升 PR；代码靠 `Source freshness` 标新旧 | **单调信任 + 全局三态扫改**：`verified[].at >= generated.at` 人工盖章（`vault-lint --approve-human`）、`stale_after` 告警、`/vault-correct` 三态 CAS 全局扫改（历史记录字节锁定） |
| **消费与跨库复用** | 由 `teamai pull` 分发至 20+ 编程工具、由 `teamai-recall` 子 Agent 消费；靠 `teamai.yaml` / Role & Project Namespace 分层 | 本机/CI 零锁定消费 + 60 FPS 3D WebGL 图谱 + 可选 Opt-In MCP Server；跨卷通过 `vault-query --federated --patterns-path` + Fail-Closed DLP 门禁（`sanitize_check --strict`）联邦复用 |

---

### 4. 单一权威分工与协同闭环（避免双脑冲突）

- **按事实类别划分单一权威（不双向手工复制正文）**：
  1. **TeamAI 团队仓库掌管**：Skills / Rules / Hooks / MCP 分发资产、会话摩擦短周期 `learnings/`、源码自动提取的 `teamwiki/evidence/code/` 与 Scorers / Benchmarks。
  2. **OKF v0.3 知识卷掌管**：战略目的论（`purpose.md`）、跨源异构原件归档（`raw/`）、实体主档、跨文档架构综合（`wiki/synthesis/`）与经人工盖章的权威结论。
- **单向流转与联邦消费**：
  - **上行提炼**：`teamai` 捕获的高频 `learnings/` 达到晋升阈值（置信度 `>= 0.90`、`>= 5` upvote、`>= 2` 贡献者、`>= 14` 天）后晋升为团队 `rules/`/`skills/`，其沉淀出的通用架构模式再归档入 OKF 知识卷 `wiki/patterns/`。[^teamai-knowledge]
  - **下行复用**：公开净室 OKF 知识卷（如本 `teamai-vault`）直接通过 `vault-query --federated --patterns-path` 挂载给下游私有知识卷做零基建联邦检索，成熟规则再按需以单向 PR 投影至 `teamai` 团队仓库的 `docs/` 或 `rules/`。

## 开放论题验证

1. **对 [purpose.md](../../purpose.md) Thesis 1 的验证**：将分散在指南与设计稿中的 `teamai import`、`teamai codebase`、`teamai recall`、`teamai ci extract-mr` 与常见排坑收束为单页全生命周期速查，显著降低人类工程师与 Agent 检索 TeamWiki 操作细节的上下文成本。
2. **对 [purpose.md](../../purpose.md) Thesis 2 的验证**：通过 7 维结构化对比与单向流转图，明确划清了执行态 TeamWiki（代码仓映射、源码新鲜度、采纳率）与规范态 OKF 知识卷（不可变 `raw/`、认识论边、单调信任与三态纠偏）的职责边界，消除了双脑漂移风险。
3. **对 [purpose.md](../../purpose.md) Thesis 3 的验证**：本文 100% 依据公开开源原件整理，无任何私有路径、内部域名或组织标识，可直接作为下游业务卷通过 `--federated` 检索的规范对比参考。

## 关联知识节点

- 核心概念：[Git 原生团队记忆、Recall 排序与代码知识图谱](../concepts/git-native-memory-and-recall.md) · [TeamAI 三层能力体系与双通道流转](../concepts/three-layer-teamai-architecture.md)
- 工程模式：[执行态 TeamWiki 与规范态 OKF 知识卷的事实边界](../patterns/teamai-vs-okf-vault-boundaries.md)
- 源摘要：[TeamAI CLI README、产品概览与 package.json 摘要](../sources/teamai-readme-and-overview.md) · [Git 原生记忆与团队智能平台历史设计稿摘要](../sources/teamai-memory-and-intelligence-designs.md)
- 顶层综合：[TeamAI 架构全景综合与开放论题审计](teamai-architecture-synthesis.md)

[^teamai-knowledge]: TeamAI Team Context Guide (`raw/teamai-guide-knowledge.md`).
[^teamai-overview]: TeamAI Product Overview (`raw/teamai-product-overview.md`).
[^teamai-readme]: TeamAI CLI README (`raw/teamai-README.zh-CN.md`).
[^design-git-native-memory]: Git-Native Memory System Design (`raw/teamai-design-git-native-memory.md`).
