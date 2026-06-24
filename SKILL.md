---
name: project-loop-bootstrap
description: 初始化、恢复、审计和迁移基于磁盘状态机的长期 Codex Agent Loop 项目。Runtime 1.3.0 使用双平面状态机，解决 pause_requested 导致控制层自锁的问题。
version: 1.3.0
---

# Project Loop Bootstrap

## 核心原则

1. `/goal` 是唯一长期 Loop Driver。
2. Skill 只执行有限初始化、审计、恢复和迁移工作流。
3. `STATE.json` 是唯一控制状态源；不得以 `PAUSE_REQUESTED` 文件作为门禁。
4. 工作面和控制面分离：
   - `operational_state=running`：允许当前任务业务操作。
   - pause/blocked：禁止业务写入，但始终允许 `loopctl.py`、验证器和只读诊断。
5. 暂停恢复必须分两步：先恢复项目控制状态，再由用户执行 `/goal resume`。
6. Stop Hook 不得返回 `decision:block`；暂停时返回 `continue:false` 结束当前回合。
7. Watchdog 的 stale heartbeat/progress 默认仅告警；确定性异常才请求项目暂停。

## 新项目流程

```text
识别场景 → 初始化 Runtime → 保存完整任务 → 生成阶段/Queue/Coverage → Preflight → 输出 Watchdog 与 /goal 命令 → Skill 结束
```

不得在初始化阶段开始业务任务或自动执行 `/goal`。

## 恢复流程

先执行：

```bash
python3 scripts/loopctl.py diagnose
```

暂停状态：

```bash
python3 scripts/loopctl.py resume --reason "operator resume" --reset-transient
```

阻塞状态：

```bash
python3 scripts/loopctl.py resume --reason "blocker resolved" --clear-blocker --reset-transient
```

随后才输出或提示用户执行：

```text
/goal resume
```

不得让 Agent 在 Guard 拦截后重复尝试同一业务工具。

## 旧项目迁移

检测到 state schema v1、`pause_requested` 字段或 `PAUSE_REQUESTED` 文件时，不得直接继续 Goal。执行：

```bash
python3 <skill-root>/scripts/migrate_runtime.py --project-root <project-root>
```

迁移完成后运行 `loopctl diagnose`，再按两段式流程恢复。

## 运行期控制命令

- `loopctl.py status`
- `loopctl.py diagnose`
- `loopctl.py validate`
- `loopctl.py pause`
- `loopctl.py acknowledge-pause`
- `loopctl.py resume`
- `loopctl.py block`
- `loopctl.py migrate-legacy`

## 完成边界

Skill 完成于：项目 Runtime 已安装、任务已原子化、覆盖矩阵完整、Preflight 通过、已输出 Goal 命令。长期业务执行由项目 `/goal` 接管。
