# Agent Loop Runtime 1.3.0

本 Runtime 使用双平面状态机：业务工作面与始终可访问的控制面。

关键命令：

```bash
python3 scripts/loopctl.py status
python3 scripts/loopctl.py diagnose
python3 scripts/loopctl.py pause --reason "manual pause"
python3 scripts/loopctl.py resume --reason "operator resume" --reset-transient
python3 scripts/recover_project.py
```

阻塞恢复：

```bash
python3 scripts/loopctl.py resume --reason "blocker resolved" --clear-blocker --reset-transient
```

旧版项目存在 `pause_requested` 或 `PAUSE_REQUESTED` 时：

```bash
python3 scripts/loopctl.py migrate-legacy
```

完成项目控制状态恢复后，再在 Codex 中执行 `/goal resume`。
