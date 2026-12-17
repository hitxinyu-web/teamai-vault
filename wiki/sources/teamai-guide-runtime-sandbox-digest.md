---
title: "Sandbox 运行时指南精编译（隔离容器、凭据边界与 CI 基准沙箱）"
type: source-summary
description: "raw/teamai-guide-runtime-sandbox.md（675 行）逐行精编译：6 大 Sandbox Provider、预热镜像、挂载与网络隔离、凭据允许列表与 localhost 改写、App 封装器及 18 项错误码。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - architecture/runtime-protocol
  - architecture/security
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "8fa0b2395585fa9991266ecf8a158bd7947def39368e7a98fcbf02cc661d8a00"
sources:
  - id: teamai-runtime-sandbox
    resource: "/raw/teamai-guide-runtime-sandbox.md"
    title: "TeamAI Sandbox Runtime Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:05:00Z" }
aliases:
  - "TeamAI Sandbox Runtime Digest"
  - "Sandbox Isolation"
x-kc-extends:
  - "/wiki/concepts/step-runtime-protocol.md"
x-kc-corroborates:
  - "/wiki/synthesis/teamai-permissions-and-security-boundaries.md"
  - "/wiki/sources/teamai-guide-benchmarks-digest.md"
  - "/wiki/synthesis/teamai-effectiveness-measurement-and-baseline.md"
---

# 📥 Sandbox 运行时指南精编译（隔离容器、凭据边界与 CI 基准沙箱）

## TL;DR
- **6 大 Provider 与真沙箱 vs. worktree 边界**：`teamai-runtime-sandbox` 支持 `sbx`、`docker`、`podman`、`seatbelt`、`bwrap` 与 `vercel`。其中仅 **`sbx`**、**满足条件的 `docker`**（Docker Desktop 或 Linux Engine `26.0.0+` / `25.0.5` / `23.0.11` 且镜像含 `node`）及 **`vercel`** 能提供受滤网控制的 **`isolation: sandbox`**（支持 `permissions: unattended`）；VM 内 Docker（Colima/Rancher/Lima）、`podman`、`seatbelt` 与 `bwrap` 均降级为 **`isolation: worktree`**，**绝不**接收严格沙箱或无人值守步骤。[^teamai-runtime-sandbox]
- **镜像、预热缓存与挂载契约**：`docker`/`podman` 镜像不打包业务代码，需具备 `/bin/sh`、步骤工具、`git`、`tzdata` 与 `node`（缺 `node` 无滤网降级且无法评判）；`warm` 支持跨步骤共享 `teamai-warm:<key>`（`vercel` 支持 `expiration` 1h–30d）；容器按宿主机同路径挂载工作区（`.git` **只读**，`HOME` 为独立空目录），SELinux 宿主机附 `:z` 标签。[^teamai-runtime-sandbox]
- **严格环境变量与凭据网关改写**：宿主机 `~/.claude`、Keychain、`~/.codex`、`$HOME`、`GH_TOKEN`、`SSH_AUTH_SOCK` 均不进容器；仅步骤 `requires.env`、工作流 `env` 与 `credentials` 经 `docker exec -e NAME` 注入（严禁经 CLI 参数或落盘）。`localhost`/`127.0.0.1`/`::1` 凭据 URL 在 Docker Desktop/`sbx` 改写为 `host.docker.internal`，在 Podman 改写为 `host.containers.internal`，在 **Linux Docker Engine 与 `vercel` 直接报 `bad_option` 拒启**。[^teamai-runtime-sandbox]
- **沙箱内评判与 App 封装器限制**：仅 `docker` 支持容器内评判（只读挂载 `/evidence` + 内部隔离网 `<name>-net` + `<name>-proxy` 过滤），且**仅支持环境变量 API Key / OAuth Token（不支持 `codex: login`）**；`sbx`/`podman` 需回退 `tools`。`teamai-sandbox-<tool>` 仅供 T3/Paseo 外层包裹（`through: sandbox`），**本版本不支持原生 Windows（`C:\` 路径需改用 WSL2 或 `--driver local`）** 与 `requires.network: false`。[^teamai-runtime-sandbox]

---

## 核心条款与要点

### 1. 6 大 Provider 隔离级别与网络/系统边界

| Provider | 运行机制与要求 | 网络可达性与代理 | 实际隔离等级 (`isolation`) | 关键 OS / 版本约束 |
| :--- | :--- | :--- | :--- | :--- |
| **`docker`** | 容器（`--user <uid>:<gid>`）；镜像需 `/bin/sh`、`git`、`tzdata`、`node` | 独立内部网 + `HTTPS_PROXY`/`HTTP_PROXY` 过滤代理；允许非宿主机与凭据指定宿主机端口 | **`sandbox`**（Desktop 或 Linux `26.0.0+`/`25.0.5`/`23.0.11` + `node`）；VM 版（Colima/Lima/Rancher）降为 **`worktree`** | 老版本 Docker 因 CVE-2024-29018 放行 DNS 出内部网故降级；Linux Engine 无 `host.docker.internal` |
| **`sbx`** | Docker Sandboxes microVM（用户 `agent`）；启动前只读校验 `sbx policy check` | 受 `sbx policy`（`balanced`/`deny-all` + `allow network`）控制 | **`sandbox`** | **不支持容器内评判**；`sbx` 默认转发 SSH agent 且代理注入全局 `sbx secret set github`，严格步骤显式 `env -u GH_TOKEN` 并扣留 `HOME`/`XDG_*`/`SBX_*`/`DOCKER_*` |
| **`vercel`** | 云端临时沙箱（双向同步代码/工作目录/`out`，不回传 `.git`/工作流目录） | 完全**无法连宿主机**（凭据含 `localhost` 报 `bad_option`） | **`sandbox`** | `timeout` 范围 `1m`–`5h`（默认 `步骤限时+5m` 或 `45m`）；超 `4h55m` 报 `bad_option`；残留名 `teamai-<home id>-<run>-<attempt>` |
| **`podman`** | 无根容器（`--userns keep-id`）；macOS 须先 `podman machine start` | 经 `host.containers.internal` 可达宿主机全部端口（无滤网） | **`worktree`** | Rootless 网络无法挂载评判滤网，不能跑 `unattended` 或沙箱内评判 |
| **`seatbelt`** | macOS `sandbox-exec` 沙箱进程；读写工作区/`out`/工具主目录，`.git` 与 `PATH` 仅只读 | 仅连 `credentials` 指定宿主机端口；Unix socket 限自身目录 + DNS | **`worktree`** | 须 **macOS 14+**；不可嵌套沙箱；**无 PID 命名空间**（`setsid` 子进程可逃逸）；macOS 允许他进程读 argv 命令行 |
| **`bwrap`** | Linux Bubblewrap；隔离 PID/IPC/User 命名空间 + 空 `HOME`/`TMPDIR` | **共享宿主机网络命名空间**（可达所有端口与抽象 Unix socket） | **`worktree`** | Ubuntu 24.04+ AppArmor 拦截用户命名空间或未装 `bubblewrap` 时报 `sandbox_unavailable` |

---

### 2. Sandbox 档案（`sandboxes/`）与 Driver 配置 Schema

- **档案查找顺序**：① `~/.teamai/sandboxes/<name>.yaml` 或 `SANDBOX.yaml` → ② 团队仓 `sandboxes/<name>.yaml` 或 `SANDBOX.yaml` → ③ 内置档案（`default`/`teamai-default` [`sbx`]、`sbx`、`docker`、`podman`、`seatbelt`、`bwrap`、`vercel`）。文件夹存在但缺 `SANDBOX.yaml` 直接失败不回退；含软链报 `sandbox_profile_invalid`。[^teamai-runtime-sandbox]
- **档案合法键**：
  - 通用必填：`provider`（`sbx`/`docker`/`podman`/`seatbelt`/`bwrap`/`vercel`）。
  - `docker`/`podman` 仅允许：`provider`、`image`、`warm`（`prepare` 或 `containerfile` 二选一 + `cache` 文件列表，拒绝越界软链，构建期无凭据，保存为 `teamai-warm:<key>`）。
  - `sbx`：`provider`、`agent`（`claude`/`codex`/kit 路径，禁设 `agent: shell` 报 `bad_option`）、`warm`（仅 `prepare`；`sbx 0.53` 另留 `sandbox-kit-assembled:<hash>`）。
  - `seatbelt`/`bwrap`：仅 `provider`（禁止在档案写 `credentials` 或 `max_parallel`）。
  - `vercel`：`provider`、`timeout`、`runtime`、`provider_auth`（覆盖 `VERCEL_TOKEN`/`VERCEL_TEAM_ID`/`VERCEL_PROJECT_ID`/`VERCEL_OIDC_TOKEN` 源）、`warm`（`prepare` + `expiration` 最短 `1h` 默认 `30d`）。
- **Driver 定义（`drivers/<name>.yaml`）**：`runtimes[]` 中 `use: sandbox`、`sandbox: <profile>`（默认 `default`）的 `options` **仅允许 `credentials`（`<ENV>: env:<ENV>` 或 `codex: login`）与 `max_parallel`**（出现如 `imgae` 等非法键报 `bad_option`）；Wrapped App 仅支持 `sandbox` 在外层（`use: t3`, `through: sandbox`），内层放 `sandbox` 报 `driver_invalid`。[^teamai-runtime-sandbox]

---

### 3. 挂载隔离、`setup` 校验、沙箱内评判与 App 封装器

- **工作区挂载与工具主目录**：`docker`/`podman` 按与宿主机相同路径挂载 worktree（RW）、`<repo>/.git`（**RO**，容器内 `git commit` 失败，由宿主机关闭 hook 提交）、`out`（RW）、`CLAUDE_CONFIG_DIR`（每 attempt 独立，供 `teamai-score` 与 `session: { from }` 复用）、`TEAMAI_RUN_DIR`（RW）、`TEAMAI_WORKFLOW_DIR`（RO）及私有 `/tmp` 级主目录。`setup` 先于步骤在容器内以**仅 `setup.requires.env`** 运行（`env -u` 清除步骤键且不传 `credentials`），若退出非零或把密钥写入文件（如 `.npmrc`）分别报 `setup_failed` / `setup_secret`。[^teamai-runtime-sandbox]
- **登录门禁与 `ANTHROPIC_BASE_URL` 提醒**：提示步骤需在 `credentials` 提供 `CLAUDE_CODE_OAUTH_TOKEN` / `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` 或 `OPENAI_API_KEY` / `CODEX_API_KEY` / `codex: login`（或 `sbx` 内置登录）；无法在沙箱登录则报 `tool_unavailable`，**绝不回退宿主机 `tools`**（命令行步骤免登录）。当宿主机设了 `ANTHROPIC_BASE_URL` 而 `sbx` 用内置登录时，首步告警并忽略该变量，除非同时加入 `credentials`。[^teamai-runtime-sandbox]
- **沙箱内评判（`docker` 专属）**：仅挂载只读 `/evidence`，走 `<name>-net`（`internal`）+ `<name>-proxy`（仅放行模型域名或网关），`access: read`（Claude）或 `full`（Codex）。**评判无工具主目录**，因此 `codex: login` 不可用于评判（缺少环境凭据触发 `confined_pending`）。[^teamai-runtime-sandbox]
- **`teamai-sandbox-<tool>` 封装器（T3 / Paseo）**：包含 `teamai-sandbox-{claude,codex,codebuddy,opencode}`（`opencode` 仅限免费模型）及自定义软链 `teamai-sandbox-<instance>`；仅限 `sbx` 或带滤网 `docker`；在 `teamai` attempt 外或原生 Windows 上运行一律以退出码 **`2`** 退出。[^teamai-runtime-sandbox]

---

### 4. 恢复、超时、错误码与当前版本不支持项

- **限制与中断恢复**：触及 `timeout` / `max_turns` / `budget` 且配 `on_limit: end_turn` 时保留工作并记录 `"status": "succeeded"`、`"limit": "budget"`；停止/删除容器超时限 **10 秒**（超时报 `cancel_failed` 或 `未关闭` 需 `--release <attempt>`）；引擎被杀后可经 `teamai workflow resume` / `retry` 按 `teamai.owner` 标签或 `teamai-<home id>-<run>-<attempt>` 前缀回收孤儿容器。[^teamai-runtime-sandbox]
- **18 项核心错误码**：`sandbox_unavailable`、`tool_unavailable`、`credential_missing`、`confined_pending`、`bad_option`、`sandbox_profile_not_found`、`sandbox_profile_invalid`、`sandbox_failed`、`cancel_failed`、`Not closed`（`未关闭`）、`runtime_interrupted`、`isolation_unproven`、`credentials_pending`、`tool_unsupported`、`setup_failed`、`setup_secret`、`runtime_failed`、`driver_invalid`。[^teamai-runtime-sandbox]
- **当前版本明确不支持（`## 这个版本还不支持`）**：① 步骤级网络禁用规则（`requires.network: false` 进 `unenforced`）；② 基于工具本地登录态的沙箱评判；③ 原生 Windows（`C:\` 路径无法跨入 Linux 沙箱，须改用 WSL2 或 `--driver local`）。[^teamai-runtime-sandbox]

---

## 关联知识节点

- 核心概念与综合：[步骤运行时协议 v1 (Step Runtime Protocol)](../concepts/step-runtime-protocol.md) · [TeamAI 权限治理与安全边界](../synthesis/teamai-permissions-and-security-boundaries.md)
- 量化与基准：[Benchmarks 指南精编译](teamai-guide-benchmarks-digest.md) · [TeamAI 组织提效量化与多角色基线建立指南](../synthesis/teamai-effectiveness-measurement-and-baseline.md)
- 进阶工作流：[Workflow 进阶指南精编译](teamai-guide-workflow-advanced-digest.md)

[^teamai-runtime-sandbox]: TeamAI Sandbox Runtime Guide (`raw/teamai-guide-runtime-sandbox.md`).
