# Changelog

## 1.3.0

- 修复 `pause_requested` 导致控制层自锁、无法恢复、Goal 重复撞击 Guard 的问题。
- 引入 Runtime schema v2 和 `operational_state` 双平面状态机。
- 移除 `PAUSE_REQUESTED` 作为状态源；提供旧版迁移。
- 新增 `scripts/loopctl.py` 与原子控制状态转换。
- 暂停/阻塞时保持诊断、验证、迁移、恢复和只读检查可用。
- Stop Hook 在暂停状态返回 `continue:false`，绝不创建 continuation。
- Watchdog 将 stale heartbeat/progress 默认降级为 warning；确定性熔断才请求暂停。
- 新增 `WATCHDOG_STATUS.json`，避免重复写入相同诊断。
- 明确项目状态恢复与 `/goal resume` 的两段式流程。
- 增加死锁回归、控制面白名单、Watchdog 告警、旧版迁移和恢复保持任务位置测试。

## 1.2.0

- Skill 内嵌唯一 Runtime 模板，生成项目与 Skill 解耦。
