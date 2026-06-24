# Project Loop Bootstrap Skill 1.3.0

用于初始化、审计、恢复和迁移长期 Codex Agent Loop 项目。

## 1.3.0 核心修复

旧设计把 `pause_requested` 当作全局门禁，导致 Guard 连诊断、恢复和状态更新也一并拦截。新版采用双平面状态机：

```text
工作面：running 时执行原子任务
控制面：始终允许 status / diagnose / validate / pause / resume / block / migrate
```

不再使用 `PAUSE_REQUESTED` 文件作为状态源。暂停或阻塞时，业务写入被禁止，但 `scripts/loopctl.py` 和只读诊断始终可用。

## 新项目

```bash
python3 scripts/init_project.py --project-root /path/project --project-name "Name" --project-type research --task-file /path/task.md
```

## 恢复

```bash
cd /path/project
python3 scripts/loopctl.py diagnose
python3 scripts/loopctl.py resume --reason "operator resume" --reset-transient
```

如果是 blocker：

```bash
python3 scripts/loopctl.py resume --reason "blocker resolved" --clear-blocker --reset-transient
```

然后在 Codex 中执行 `/goal resume`。

## 迁移旧项目

```bash
python3 scripts/migrate_runtime.py --project-root /path/project
```

迁移会备份 Runtime、安装 v1.3.0、把 schema v1 状态转换为 schema v2，并清理旧 `PAUSE_REQUESTED` 标志。
