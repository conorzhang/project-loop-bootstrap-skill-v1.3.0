# Project Agent Rules

1. `STATE.json` 与 `QUEUE.json` 是唯一项目状态源；不得使用 `PAUSE_REQUESTED` 作为状态源。
2. `/goal` 是唯一长期 Loop Driver。
3. 每轮只执行一个原子任务。
4. 未通过验证和 Reviewer 的任务不得完成。
5. `operational_state=running` 时才允许业务执行。
6. 暂停或阻塞时必须转入控制面，使用 `scripts/loopctl.py`；不得重复撞击 Guard。
7. Stop Hook、Watchdog、Reviewer 和 Skill 不得创建第二个 continuation。
8. Watchdog 的 heartbeat/progress 超时默认仅告警；只有确定性异常和计数熔断才请求项目暂停。
9. 项目暂停与 Codex Goal 暂停是两个动作：先通过 loopctl 管理项目状态，再由用户使用 `/goal pause` 或 `/goal resume` 管理线程 Goal。
10. 只有 Final Gate 通过才允许项目完成。
