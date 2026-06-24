# 控制面恢复设计

Runtime 1.3.0 将“项目是否可执行业务任务”与“控制层是否可访问”彻底分离。

- 工作面：只在 `operational_state=running` 时开放。
- 控制面：除项目完成外始终开放，只能通过 `loopctl.py` 进行状态转换。
- 单一状态源：`STATE.json`。不再使用 `PAUSE_REQUESTED` 文件作为门禁。
- 两段恢复：先恢复项目状态，再恢复 Codex Goal。

```text
loopctl diagnose
→ loopctl resume
→ /goal resume
```

Watchdog 的普通心跳超时只告警，避免因额度限制、网络暂停或人工离开触发硬暂停。只有状态损坏、无进展计数、重复失败和陈旧锁等确定性条件才请求暂停。
