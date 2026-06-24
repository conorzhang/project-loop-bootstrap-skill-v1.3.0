# 项目契约

每个项目必须有：

- `PROJECT_MANIFEST.json`：项目身份和文件入口。
- `task-brief.md`：完整需求源。
- `GOAL.md`：最终目标和完成判据。
- `STATE.json`：唯一当前状态源。
- `QUEUE.json`：唯一任务队列。
- `COVERAGE.json`：需求覆盖映射。
- `BUDGET.json`：重试、时间和无进展限制。
- `HEARTBEAT.json`：存活与真实进展。
- `CHECKPOINT.md`：最后一致状态。
- `FINAL_ACCEPTANCE.md`：最终门禁。

磁盘状态与会话记忆冲突时，以磁盘为准。
