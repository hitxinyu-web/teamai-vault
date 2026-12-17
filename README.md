# 🧠 `teamai-vault` — Tencent `teamai-cli` (`v0.22.0`) × OKF v0.3 Clean-Room Wiki

> 📖 **[全屏 Markdown 知识门户 → hitxinyu-web.github.io/teamai-vault](https://hitxinyu-web.github.io/teamai-vault/)** · 🌐 **[60 FPS 3D WebGL 知识图谱 → /graph.html](https://hitxinyu-web.github.io/teamai-vault/graph.html)** · `OKF v0.3` · `Apache-2.0`
>
> **用 [GoogleCloudPlatform/knowledge-compiler](https://github.com/GoogleCloudPlatform/knowledge-compiler) 编译腾讯开源团队 AI 基础设施 [Tencent/teamai-cli](https://github.com/Tencent/teamai-cli) (`v0.22.0`)**。
>
> 本仓库采用 **「单一权威图谱 + 人机双消费面」** 设计：底层 `wiki/` 32 篇原子笔记（加 1 份技能演进台账）同时服务于 **AI Agent（经 `index.md` + `purpose.md` + BM25 `vault-query --expand-hops 1`）** 与 **人类学习者（经本页 L1 → L2 → L3 路线图与 3D WebGL 图谱）**，100% 公开纯净室、零私有组织信息、通过 `vault-lint --strict` + 上游 OKF `validate.py` + `sanitize_check --strict` 三重门禁。

---

## 🧭 人类渐进学习路线图（L1 → L2 → L3 · Diátaxis × 深度分层）

*以下路线图只做结构编排，全部链接直达底层单一权威 `wiki/` 笔记（每篇顶部均配 3–5 条 `TL;DR`）：*

### 🟢 L1 · 快速上手层（15 min · 建立心智模型与体感）
1. **认识工具与生态**：[Tencent teamai-cli (v0.22.0)](wiki/entities/teamai-cli.md) · [TeamAI 多工具适配生态](wiki/entities/teamai-agent-ecosystem.md)
2. **看懂三层能力与双通道**：[TeamAI 三层能力体系与双通道流转](wiki/concepts/three-layer-teamai-architecture.md)
3. **官方总览速查**：[TeamAI CLI README、产品概览与 package.json 摘要](wiki/sources/teamai-readme-and-overview.md)

### 🔵 L2 · 深度功能与治理层（30–45 min · 团队落地与排坑）
4. **分层分发、Git 平台与灰度固定**：[分层分发、作用域与版本固定](wiki/concepts/layered-distribution-and-scopes.md) · [TeamAI 权限治理与安全边界](wiki/synthesis/teamai-permissions-and-security-boundaries.md) · 精编译（[Distribution](wiki/sources/teamai-guide-distribution-digest.md) / [Providers](wiki/sources/teamai-guide-providers-digest.md) / [Sharing](wiki/sources/teamai-guide-sharing-digest.md) / [Reference](wiki/sources/teamai-guide-reference-digest.md)）
5. **Git 原生记忆与代码图谱**：[Git 原生团队记忆、Recall 排序与代码知识图谱](wiki/concepts/git-native-memory-and-recall.md)
6. **工作流、评分器与自改进**：[Workflow-First、默认评分器与自改进闭环](wiki/concepts/workflow-scorer-self-improvement-loop.md) · [默认工作流与默认评分器契约摘要](wiki/sources/teamai-workflows-and-scorers-defaults.md) · [Workflow 基础指南精编译](wiki/sources/teamai-guide-workflow-digest.md) · [Self-Improvement 指南精编译](wiki/sources/teamai-guide-self-improvement-digest.md) · [Benchmark、Dashboard、用量上报与评分器指南摘要（总览导览）](wiki/sources/teamai-measurement-guides-summary.md) · 逐篇精编译（[Benchmarks](wiki/sources/teamai-guide-benchmarks-digest.md) / [Scorers](wiki/sources/teamai-guide-scorers-digest.md) / [Dashboard](wiki/sources/teamai-guide-dashboard-digest.md) / [Reporting](wiki/sources/teamai-guide-reporting-digest.md)）
7. **组织提效量化与三角色基线**：[TeamAI 组织提效量化与多角色基线建立指南](wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md)
8. **多工具与 Windows 落地避坑**：[多工具投递路径、Hook 等待预算与常见边界](wiki/patterns/multi-tool-delivery-and-hook-boundaries.md) · [Windows 钩子与长路径指南精编译](wiki/sources/teamai-guide-windows-digest.md)
9. **运维诊断与安全卸载**：[锁文件、诊断修复与安全卸载排坑](wiki/patterns/lock-uninstall-and-troubleshooting.md)
10. **TeamWiki 实操与防双脑冲突边界**：[执行态 TeamWiki 与规范态 OKF 知识卷：受众、对比与事实边界](wiki/patterns/teamai-vs-okf-vault-boundaries.md) · [TeamWiki 全生命周期实操与 CLI 速查指南](wiki/synthesis/teamwiki-usage-and-cli-reference.md)
11. **上游工程红线**：[TeamAI CLI 工程契约与架构红线摘要 (AGENTS.md)](wiki/sources/teamai-engineering-contract.md)

### 🟣 L3 · 专家级原理与架构演进层（按需深研）
12. **步骤运行时与高级工作流协议**：[步骤运行时协议 v1 (Step Runtime Protocol)](wiki/concepts/step-runtime-protocol.md) · [Sandbox 运行时指南精编译](wiki/sources/teamai-guide-runtime-sandbox-digest.md) · [Workflow 进阶指南精编译](wiki/sources/teamai-guide-workflow-advanced-digest.md)
13. **历史设计演进脉络**：[Git 原生记忆与团队智能平台历史设计稿摘要](wiki/sources/teamai-memory-and-intelligence-designs.md)
14. **顶层架构综合与论题验证**：[TeamAI 架构全景综合与开放论题审计](wiki/synthesis/teamai-architecture-synthesis.md)

---

## 🤖 给 AI Agent 与下游业务卷的消费方式

- **渐进披露入口**：先读 [purpose.md](purpose.md)（Layer 0 意图）与 [index.md](index.md)（OKF v0.3 总目录）。
- **零基建联邦检索（作为 `--patterns-path` 挂接到任意私有业务卷）**：
  ```bash
  vault-query "teamai recall 置信度" --vault ./your-private-vault --federated --patterns-path ./teamai-vault
  ```
- **本地 60 FPS 3D WebGL 图谱**：
  ```bash
  vault-graph . --serve --port 8765
  ```

---

## 🔄 自动化上游巡检与增量编译闭环

本仓库内置无人值守的上游变更侦察流水线，追踪 [`Tencent/teamai-cli`](https://github.com/Tencent/teamai-cli) 的版本与文档演进：

- **输入锁文件**：[`upstream-manifest.json`](upstream-manifest.json) 精确锁定 `Tencent/teamai-cli` 的 Commit SHA、版本号（`v0.22.0`）及 26 份 `raw/` 原件的 SHA-256。
- **每周自动巡检**：[`.github/workflows/upstream-watch.yml`](.github/workflows/upstream-watch.yml) 每周一 `10:00 (UTC+8)` 自动运行（亦支持手动 **Run workflow** 触发）：
  1. 拉取 `Tencent/teamai-cli`，通过 [`.github/scripts/check_upstream.py`](.github/scripts/check_upstream.py) 逐一比对白名单文件的 SHA-256，并扫描 `watch_globs` 发现新增指南；
  2. 一旦检测到脏文件或未纳管新增文档，自动切新分支同步 `raw/` 与 `upstream-manifest.json`，反查受影响的 `wiki/` 笔记清单（Blast Radius）；
  3. 自动开启 **Draft PR**，维护者切到该分支让 Agent 按 `git diff -- raw/` 做增量编译 → 通过三重 CI 门禁合入 `main` → 对变更笔记执行 `--approve-human` 重新盖章。

---

## 🛡️ 贡献与信任分层（OKF v0.3 §5.3）
- 所有 AI 或社区 PR 提交的新笔记默认省略 `verified:`（以 `unverified` 起步）；
- Maintainer 审阅后执行 `vault-lint . --approve-human <note> --actor human:<github-handle>` 盖章升层为 `human-reviewed`；
- 每次 Push / PR 自动通过 `.github/workflows/ci.yml` 三重门禁（KC `vault-lint --strict` + 上游 OKF `validate.py` + `sanitize_check --strict` + `GEMINI.md` 上游协议不变量守卫）。
