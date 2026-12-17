---
title: "Windows 钩子与长路径指南精编译（Git Bash 派发、变量引号与 core.longpaths）"
type: source-summary
description: "raw/teamai-guide-windows.md（51 行）逐行精编译：Windows 下 Git Bash 绝对路径与多工具 shell 派发、teamai doctor 验证、含空格家目录环境变量引号、pull/init 的 core.longpaths 注入与故障排查。"
created: "2026-12-17"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - pattern/operations
  - pattern/troubleshooting
  - depth/l2-operations
  - diataxis/reference
status: stable
source_sha256: "0f2941bb70aed1eb785984c9b225394b84435a6d763355f88f52ce527ada63d5"
sources:
  - id: teamai-windows
    resource: "/raw/teamai-guide-windows.md"
    title: "TeamAI Windows Hooks Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:35:00Z" }
aliases:
  - "TeamAI Windows Hooks Guide Digest"
  - "Windows core.longpaths & Git Bash"
x-kc-extends:
  - "/wiki/patterns/multi-tool-delivery-and-hook-boundaries.md"
x-kc-complements:
  - "/wiki/patterns/lock-uninstall-and-troubleshooting.md"
  - "/wiki/entities/teamai-cli.md"
---

# 📥 Windows 钩子与长路径指南精编译（Git Bash 派发、变量引号与 core.longpaths）

## TL;DR
- **多工具 Shell 派发而非 WSL**：TeamAI 在 Windows 写入的 Hook 使用 **Git Bash 绝对路径**（绝不走 WSL）；WorkBuddy 使用内置 shell、ZCode 使用 Node，未检测到可用 shell 的工具将被跳过——只要 `teamai doctor` 通过即可正常触发。[^teamai-windows]
- **正斜杠 + 双引号防家目录空格**：`TEAMAI_HOOK_DIR` 统一以正斜杠展开且 TeamAI **不自动加引号**；当用户主目录含空格（如 `<USER_HOME>` 带空格）时，命令中必须写成 `"${TEAMAI_HOOK_DIR}/..."` 双引号包裹（Git Bash / PowerShell / Node 均兼容正斜杠）。[^teamai-windows]
- **进程级 `core.longpaths` 注入与边界**：Windows 上 TeamAI 为其拉起的每个 Git 进程（含共享客户端、`teamai init` 首次克隆与 `pull` 刷新）临时开启 `core.longpaths`，**不改全局或仓库配置**；因刷新先完整检出再按角色过滤，未启用命名空间的深层 skill 同样需要长路径支持，且若 Git 配置显式写死 `core.longpaths=false`，部分 Git 版本仍需手动改为 `true`。[^teamai-windows]
- **常见失灵两类排查**：缺 Git for Windows 时退化为裸 `bash` 触发 WSL 启动器（安装后执行 `teamai hooks inject` 修复）；`teamai doctor` 误报 `gh` 未登录但 `gh auth status` 正常，多因 `doctor` 拉起 `gh` 时未携带 `APPDATA`，其余检查通过可忽略。[^teamai-windows]

---

## 核心条款与要点

### 1. Hook 验证命令与事件引用

- **PowerShell 三步验证**：
  - `teamai doctor`：核对每个已安装工具的钩子健康状态；
  - `teamai hooks list`：查看各工具的内置钩子集合；
  - 手动单步派发（以 Git for Windows `bash.exe` 实测，检查 `$LASTEXITCODE` 是否为 `0`）：
    ```powershell
    & "C:\Program Files\Git\bin\bash.exe" -lc "teamai hook-dispatch session-start --tool claude 2>/dev/null"; $LASTEXITCODE
    ```
  - 钩子事件行为基线参见基础 Harness 契约（[Sharing 指南精编译](teamai-guide-sharing-digest.md)）。[^teamai-windows]

---

### 2. Hook 目录格式与三种运行时写法

- `TEAMAI_HOOK_DIR` 路径以**正斜杠**展开（例如 `<USER_HOME>/.teamai/hooks/block-secrets.<hash>/...`），Git Bash、Windows PowerShell 与 Node 均直接识别正斜杠。
- 为兼容含空格或特殊字符的 Windows 用户名目录，脚本入口**必须对变量加引号**：
  - Shell：`command: bash "${TEAMAI_HOOK_DIR}/scan.sh"`
  - Node：`command: node "${TEAMAI_HOOK_DIR}/check.mjs"`
  - PowerShell：`command: powershell -File "${TEAMAI_HOOK_DIR}/scan.ps1"`[^teamai-windows]

---

### 3. 长路径（`core.longpaths`）与钩子不触发排查表

| 场景 / 症状 | 底层机制 | 处置要求 |
| :--- | :--- | :--- |
| **`teamai init` 克隆 / `pull` 刷新深层目录** | 即使已配角色过滤，刷新阶段仍先检出完整仓库再过滤；TeamAI 仅向自启动 Git 进程传参开启 `core.longpaths`，**不污染用户/仓级 git config** | 其他外部 Git CLI 或工具仍需单独启用长路径；若本地配置显式写了 `core.longpaths=false`，部分 Git 版本仍须显式改 `true` |
| **钩子始终不触发 / 落入 WSL** | 未安装 Git for Windows 时，派发命令退化为裸 `bash`，被 Windows 解析到 WSL 启动器 | 安装 Git for Windows 后运行 `teamai hooks inject` 重新注入绝对路径 |
| **`doctor` 报 `gh` 未登录但 `gh auth status` 正常** | `doctor` 调起 `gh` 进程时可能未传递 `APPDATA`，导致读不到凭据目录 | 若 `doctor` 其余检查均通过，可安全忽略该条 |

---

## 关联知识节点

- 实体与多工具边界：[Tencent teamai-cli (v0.22.0)](../entities/teamai-cli.md) · [多工具投递路径、Hook 等待预算与常见边界](../patterns/multi-tool-delivery-and-hook-boundaries.md)
- 运维与参考：[锁文件、诊断修复与安全卸载排坑](../patterns/lock-uninstall-and-troubleshooting.md) · [Sharing 指南精编译](teamai-guide-sharing-digest.md) · [Reference 配置参考精编译](teamai-guide-reference-digest.md)

[^teamai-windows]: TeamAI Windows Hooks Guide (`raw/teamai-guide-windows.md`).
