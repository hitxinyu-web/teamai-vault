---
title: "锁文件、诊断修复与安全卸载排坑"
type: pattern
description: "teamai-cli 日常运维排坑手册：锁文件 PID 自动回收与文件系统报错区分、安全卸载拒绝条件、共享分区 hooks 清理与跨团队平滑切换。"
created: "2026-12-16"
updated: "2026-12-17"
tags:
  - tool/teamai-cli
  - pattern/troubleshooting
  - depth/l2-operations
  - diataxis/howto
status: stable
sources:
  - id: teamai-faq
    resource: "/raw/teamai-guide-faq.md"
    title: "TeamAI FAQ & Uninstall Guide (zh-CN)"
  - id: teamai-runtime-protocol
    resource: "/raw/teamai-guide-runtime-protocol.md"
    title: "TeamAI Step Runtime Protocol Guide (zh-CN)"
  - id: teamai-dashboard
    resource: "/raw/teamai-guide-dashboard.md"
    title: "TeamAI Dashboard Guide (zh-CN)"
  - id: teamai-scorers
    resource: "/raw/teamai-guide-scorers.md"
    title: "TeamAI Scorers Guide (zh-CN)"
generated: { by: "knowledge-compiler/antigravity", at: "2026-12-17T04:35:00Z" }
aliases: []
x-kc-complements:
  - "/wiki/patterns/multi-tool-delivery-and-hook-boundaries.md"
  - "/wiki/concepts/step-runtime-protocol.md"
---

# 🛠️ 锁文件、诊断修复与安全卸载排坑

## TL;DR
- **区分两类锁错误**：进程崩溃遗留的锁（记录了已死 PID）会被下一次命令自动回收，也可由 `teamai doctor --fix` 清理；但 `Cannot acquire lock <path>: <reason>` 属文件系统故障（权限不足/磁盘满/父路径为文件），**等待其他进程结束无法解决**。[^teamai-faq]
- **安全卸载拒绝红线**：当本机仍有运行中的工作流驱动进程，或某个步骤运行时（沙箱/T3/Paseo）仍占用位置时，`teamai uninstall` 会明确拒绝删除共享数据，防止产生永远无法关闭的孤儿环境。[^teamai-faq]
- **先删项目再删用户级**：`teamai uninstall` 卸载 User Scope 时会保留本机仍登记的项目数据以及用户自建的 `drivers/`、`runtimes/`、`sandboxes/`、`tools/`；完整清理须先逐个项目卸载，再在项目外执行用户级卸载。[^teamai-faq]
- **跨团队切换保留手工修改**：`teamai init <new-repo> --force && teamai pull` 会自动删除旧团队未修改的副本，但**保留成员本地改过的副本**并提示路径，避免误删个人心血。[^teamai-faq]

## 适用场景
- 成员反馈 `init`、`pull`、`import` 或 `uninstall` 报错锁占用、拒绝卸载或残留旧团队技能。
- 运维或 CI Runner 崩溃后需要安全回收锁文件、worktree 与未关闭的运行时句柄。

## 症状/参数速查矩阵

| 报错 / 症状 | 根因 | 标准处置命令 |
| :--- | :--- | :--- |
| `Cannot acquire lock <path>: <reason>` | 磁盘满、权限不足或父路径是文件（非进程竞争） | 先修复文件系统错误再重试；勿盲目等待或强删 |
| 崩溃后 `~/.teamai` 残留死锁 | 进程异常退出未释放锁，锁内 PID 已不存在 | 运行 `teamai doctor --fix`（只删确认已死锁，不碰存活或无主锁） |
| `Cannot uninstall while teamai drives run <id>` | 本机进程仍在驱动工作流，或远端运行时句柄未关闭 | 停止驱动进程或执行 `teamai workflow cancel <run>` 后再卸载 |
| 远端容器/守护进程已死导致 `close_failed` 卡住取消 | 步骤运行时无法确认清理，引擎持续持有登录锁 | 人工确认远端无残留后执行 `teamai workflow cancel <run> --release <attempt>` |
| 卸载预览提示 `Kept for other teamai installs` | HOME 中的内置 hooks 仍被保留给其他工作区/安装 | 确认无其他安装后，先在已配置工作区运行 `teamai hooks remove`，再卸载 |
| 切换团队后 Hermes / OpenClaw 仍残留旧 skill | 两者 user scope 与项目共用单一 skill 目录 | 确认无其他项目分发该 skill 后手动删除 |
| `Error: Another teamai command is writing teamai-reports` 或同命令等锁超 10 秒 | `session push`、`migrate --push` 与 `pull` 并发写入 `teamai-reports` 互斥或本地 10 秒串行锁超时；归档写入失败已触发事务回滚 | 待另一写入命令结束后重试；若回滚也失败，按报错打印的备份路径手动恢复[^teamai-dashboard] |
| 成员完全收不到会话或步骤评判任务 | 两个生效命名空间的 `scorers/<ns>/scoring.yaml` 配置了冲突的 `batch` 布尔值（不同于 `sessions`/`isolation` 最严收敛，`batch` 冲突直接死锁） | 检查活动命名空间的 `scoring.yaml` 并统一 `batch` 取值[^teamai-scorers] |
| Windows 下 `cursor`/`workbuddy` 拒绝会话迁移，或 `teamai-finished-sessions` 缺凭据 | Windows 缺乏 `sqlite3` 会话注册机制故拒迁入；分离运行的 `attended: auto` 进程读不到仅在当前 shell 导出的凭据/URL | 在原平台导出或改用支持平台；凭据写入工具登录态、用户环境变量或 `settings.json` `env`[^teamai-dashboard][^teamai-scorers] |
| 启用 `scoring.sessions` 后会话租约中的 rubric 被莫名删除 | 本机（含某 driver 内置）存在旧版 `teamai` CLI 抢占了评判租约 | 启用前先将本机及工具内置的 `teamai` CLI 全部升级至支持 `scoring.sessions` 的版本[^teamai-scorers] |

## 预防不变量
1. **卸载前必先 `--dry-run`**：先执行 `teamai uninstall --dry-run` 核对将移除的受管路径、被保留的自建目录以及会阻止卸载的活动运行。[^teamai-faq]
2. **定向卸载单个工具与 `init --agent` 对称**：仅移除某一工具时使用 `teamai uninstall --agent <tool>`，不影响同一数据分区中其他已启用工具。[^teamai-faq]
3. **不强删有未提交改动的 worktree**：`uninstall` 只自动清理干净的失败/取消工作流 worktree；含未提交修改或 `.env` 的 worktree 会被保留并打印 `git worktree remove --force` 供人工确认。[^teamai-faq]

## 关联知识节点

- 姐妹模式：[多工具投递路径与 Hook 等待边界](multi-tool-delivery-and-hook-boundaries.md)
- 源摘要：[Dashboard 指南精编译](../sources/teamai-guide-dashboard-digest.md) · [Scorers 指南精编译](../sources/teamai-guide-scorers-digest.md) · [Git Providers 平台适配指南精编译](../sources/teamai-guide-providers-digest.md) · [Windows 钩子与长路径指南精编译](../sources/teamai-guide-windows-digest.md)
- 核心概念：[步骤运行时协议 v1](../concepts/step-runtime-protocol.md) · [分层分发、作用域与版本固定](../concepts/layered-distribution-and-scopes.md)

[^teamai-faq]: TeamAI FAQ & Uninstall Guide (`raw/teamai-guide-faq.md`).
[^teamai-runtime-protocol]: TeamAI Step Runtime Protocol Guide (`raw/teamai-guide-runtime-protocol.md`).
[^teamai-dashboard]: TeamAI Dashboard Guide (`raw/teamai-guide-dashboard.md`).
[^teamai-scorers]: TeamAI Scorers Guide (`raw/teamai-guide-scorers.md`).
