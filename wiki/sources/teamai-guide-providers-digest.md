---
title: "Git Providers 平台适配指南精编译（7 大 Provider、认证、URL 路由与企业自托管）"
type: source-summary
description: "raw/teamai-guide-providers.md（311 行）逐行精编译：7 类 Git Provider（GitHub/TGit/CNB/GitLab/GitCode/Codeup/通用 git）的 URL 自动检测、Token/CLI 认证链、非交互失败护栏、网关前缀与命名空间差异。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/distribution
  - architecture/governance
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "a05c6ae894d0819c9e17eda74b09946a6720175f1c3bab1eb280806da869d36b"
sources:
  - id: teamai-providers
    resource: "/raw/teamai-guide-providers.md"
    title: "TeamAI Git Providers Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:35:00Z" }
aliases:
  - "TeamAI Git Providers Guide Digest"
  - "GitLab TGit CNB GitCode Codeup Providers"
x-kc-extends:
  - "/wiki/entities/teamai-cli.md"
x-kc-corroborates:
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
  - "/wiki/concepts/layered-distribution-and-scopes.md"
---

# 📥 Git Providers 平台适配指南精编译（7 大 Provider、认证、URL 路由与企业自托管）

## TL;DR
- **7 大内置 Provider 分层实现**：`github`、`tgit`、`cnb` 依赖或可委托各自平台 CLI（`gh` / `gf` / `cnb`）；`gitlab`（REST v4）、`gitcode`（REST v5）、`codeup`（云效 OpenAPI）零外部 CLI 仅凭 PAT；未知 host 与 Azure Repos（`dev.azure.com/.../_git/...`）回落通用 `git`（走系统 Credential Helper / SSH Key，PR/MR 需平台手动创建）。[^teamai-providers]
- **非交互式终端严格不挂起**：当 stdin 非 TTY 或设置 `CI` / `TEAMAI_NONINTERACTIVE` 时，`github`（`gh auth login --web`）、`tgit`（`gf auth login`）、`cnb`（`cnb login`）均**不调起浏览器/device flow**，而是立即失败并提示导出对应凭据或预登录。[^teamai-providers]
- **`teamai.yaml` 与本机 `--provider` 优先级**：`init` 自动识别后写入团队仓 `teamai.yaml` 的 `provider` 字段供全员 `push`/`pull` 复用，但成员用 `--provider` 保存在本机的选择优先；自建 GitLab 走 `--provider gitlab` 时仍须配置 `GITLAB_URL` 与 `GITLAB_TOKEN`。[^teamai-providers]
- **自托管网关与命名空间细节**：GitLab 支持子路径部署与 `GITLAB_API_PREFIX`（默认 `api/v4`，适配网关改路由场景如 `api/gitlab`，同步作用于 `import --from-org`）；Codeup 仅按 SSH/HTTPS 传输区分 `CODEUP_TRANSPORT`，PAT 经运行时 `http.extraHeader` 注入不落盘 `.git/config`，且中心版需数字 `CODEUP_ORG_ID`。[^teamai-providers]

---

## 核心条款与要点

### 1. 7 大 Provider 全景对照与 URL 自动检测

| Provider | Host | 认证方式 / Token 优先级 | 默认 git email 域 | 平台特异能力与限制 |
| :--- | :--- | :--- | :--- | :--- |
| **`github`** | `github.com` | 推荐 `gh` CLI；无 TTY / 受限环境用 `GITHUB_TOKEN`（别名 `GH_TOKEN`，需 `repo` 权限） | 不设（沿用全局 git 配置） | `getDefaultBranch()` 按 `origin/HEAD` → `origin/main` → `origin/master` 探测；REST API 回退导入 PR 失败会在提炼前报告 HTTP 状态码与正文 |
| **`tgit`** | `git.woa.com` | `teamai init` 自动下载 `gf` 至 `~/.teamai/gf/`，交互终端跑 `gf auth login` 存 `~/.netrc` | `<username>@tencent.com` | **无替代 Git token**：`TGIT_TOKEN` 仅用于 REST API，不被 git 端点接受；首次交互登录后非交互环境复用 `~/.netrc` 凭据 |
| **`cnb`** | `cnb.cool` | `cnb login --host cnb.cool`（OAuth2）或 `CNB_TOKEN`（可用 `CNB_USERNAME` 覆盖）；缺 CLI 自动 `npm i -g @cnbcool/cnb-cli` | 不设（沿用全局 git 配置） | 仅实测支持公有 `cnb.cool`；OAuth 不含 `group-manage:rw` / `group-resource:rw`，CLI 建组/仓须改用 PAT；内网需自配 `TEAMAI_CNB_HOST` + `CNB_API_ENDPOINT`/`CNB_WEB_ENDPOINT`（未受支持） |
| **`gitlab`** | `gitlab.com` 或自托管 | `GITLAB_TOKEN` > `GITLAB_PRIVATE_TOKEN` > `GITLAB_PAT`（空白视作未设置，需 `api` scope）；无外部 CLI | 不设（沿用全局 git 配置） | `GITLAB_URL` **必须带 `https://` 或 `http://`**（缺 scheme 报错退出不回落）；支持非标准端口、子路径部署与 `GITLAB_API_PREFIX`；用户名查询及 MR 创建（含 reviewer 查询）各有 **30s** 超时预算 |
| **`gitcode`** | `gitcode.com` | `GITCODE_TOKEN` > `GC_TOKEN` > `~/.netrc` (`machine gitcode.com`)；交互 `init` 可粘贴 PAT 写 `0600` `~/.netrc` | 不设（沿用全局 git 配置） | Gitee 风格 REST v5（`api.gitcode.com/api/v5`）；命名空间**仅支持单层** `owner/repo`（无多级子组）；仅公有云 |
| **`codeup`** | `codeup.aliyun.com` | Git 传输走 SSH Key 或运行时 `http.extraHeader`（用户名固定 `oauth2`，可设 `CODEUP_TRANSPORT` 为 `https` 或 `ssh`）；OpenAPI 优先级 `CODEUP_TOKEN` > `YUNXIAO_TOKEN` > `~/.netrc` | 不设（沿用全局 git 配置） | 支持多级嵌套群组；不带 `.git` 的浏览器子路径 URL 歧义直接报错；中心版（默认 `openapi-rdc.aliyuncs.com`）仅 codeup 权限 PAT 需 `CODEUP_ORG_ID`（存 `~/.teamai/codeup.json`）；Region 版设 `CODEUP_API_BASE_URL` + `YUNXIAO_EDITION=region`；重复未合并 MR 返回 `409`；`teamai.yaml` `reviewers` 仅写入标题/描述不指派 `reviewerUserIds` |
| **`git`** | 任意未知 Host / Azure Repos | 系统 Git Credential Helper（HTTPS）或 SSH Key + `ssh-agent`（不读不存平台 Token） | 不设 | 完整保留克隆路径与是否含 `.git` 后缀；**不支持自动建 PR/MR**，需人工到平台创建 |

- **`teamai init <input>`（等价 `teamai init --repo <input>`）路由规则**：
  - 无域名短格式 `your-org/your-repo` → 默认 `github`；
  - 其余按域名精确匹配（`github.com` / `git.woa.com` / `cnb.cool` / `gitlab.com` / `gitcode.com` / `codeup.aliyun.com`），未命中已知域名一律走通用 `git`（**`cnb` 永不作默认 fallback**）。[^teamai-providers]
- **`--provider` 本机覆盖**：允许传入 `tgit` / `github` / `cnb` / `gitlab` / `gitcode` / `codeup` / `git`（例如给私有 `gitlab.example.com` 显式选 `gitlab` 或降级 `git`），**仅影响本机**且优先级高于团队 `teamai.yaml` 中的 `provider`。[^teamai-providers]

---

### 2. 平台认证陷阱、超时语义与 `teamai.yaml` 契约

- **GitHub / TGit / CNB 的非交互护栏**：均源于避免后台/CI 任务在 browser device flow 挂死超时；其中 CNB 在含非 CNB remote 的仓库内执行 `cnb login` 时若省略 `--host cnb.cool` 会误打到第一个 remote 报 `401`（`teamai init` 自动触发时已按 `TEAMAI_CNB_HOST` 带上 `--host`）。[^teamai-providers]
- **GitLab 自托管关键细节**：
  - 用户名查询 30 秒超时包含响应体读取，`init` 会**自动重试一次**后才报认证失败；
  - 创建 MR 共用 30 秒预算（reviewer 查询超时直接中止创建，其余 reviewer 错误按尽力而为继续）；一旦请求已发出，**超时不代表 MR 未创建**，重试前须在平台核实（分支已推送可手动建 MR）；
  - 子路径实例（如 `https://example.com/gitlab`）的部署前缀会在 API 与 clone URL 中完整保留并从项目 ID 剥离，MR 导入 URL 必须位于该实例路径下。[^teamai-providers]
- **Codeup 寻址与网页前置要求**：不支持自动建仓，须先在云效网页建好仓库；建议用带 `.git` 克隆地址或 `org/group/repo` 短格式规避 `.../repo/tree/main` 路径歧义。[^teamai-providers]
- **`teamai.yaml` 显式指定与扩展**：团队仓库配置除 `team` / `description` / `repo` / `reviewers` 外，可显式声明 `provider: <name>`；扩展新 Provider 时官方推荐采用与 GitLab 相同的纯 REST API 模式（见仓库开发者文档 `adding-a-provider.md`）。[^teamai-providers]

---

## 关联知识节点

- 实体档案：[Tencent teamai-cli (v0.22.0)](../entities/teamai-cli.md)
- 分发与配置：[分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md) · [Reference 配置参考精编译](teamai-guide-reference-digest.md) · [Distribution 分发机制指南精编译](teamai-guide-distribution-digest.md)
- 权限与排坑：[TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md) · [锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md)

[^teamai-providers]: TeamAI Git Providers Guide (`raw/teamai-guide-providers.md`).
