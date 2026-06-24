# Control Plane Policy

项目暂停或阻塞时，业务写入被禁止，但控制面必须始终可用。

允许的控制操作：

- `python3 scripts/loopctl.py status`
- `python3 scripts/loopctl.py diagnose`
- `python3 scripts/loopctl.py validate`
- `python3 scripts/loopctl.py pause --reason ...`
- `python3 scripts/loopctl.py acknowledge-pause`
- `python3 scripts/loopctl.py resume --reason ...`
- `python3 scripts/loopctl.py block --code ... --reason ...`
- `python3 scripts/loopctl.py migrate-legacy`
- 状态、队列、Checkpoint 和日志的只读检查
- 确定性验证脚本

禁止在暂停或阻塞状态下直接使用 Edit、Write 或 apply_patch 修改控制文件。所有控制状态转换必须通过 `loopctl.py` 原子执行。

`PAUSE_REQUESTED` 不再是状态源。发现旧文件时必须执行 `loopctl.py migrate-legacy`，迁移后删除该标志。
