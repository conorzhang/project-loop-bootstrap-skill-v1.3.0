# 从 1.2.x 迁移到 1.3.0

在 Skill 根目录执行：

```bash
python3 scripts/migrate_runtime.py --project-root "/absolute/path/to/project"
```

迁移完成后进入项目目录：

```bash
python3 scripts/loopctl.py diagnose
```

若迁移后的项目处于 paused：

```bash
python3 scripts/loopctl.py resume --reason "migration completed" --reset-transient
```

若处于 blocked，并且阻塞原因已解决：

```bash
python3 scripts/loopctl.py resume --reason "blocker resolved" --clear-blocker --reset-transient
```

最后在 Codex 中执行：

```text
/goal resume
```

不要直接删除或手工编辑 `STATE.json`；不要先点击 Goal 继续按钮再处理项目暂停。
