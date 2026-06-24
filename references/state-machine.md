# Runtime schema v2 状态机

## 项目状态

`goal_status` 表达项目生命周期；`operational_state` 表达当前是否允许业务执行。

```text
initializing → running
running → pause_pending → paused → resume_pending → running
running → blocked → resume_pending → running
running → final_audit → completed
```

暂停或阻塞时进入 `control_only` Guard 模式。控制面永远不能被业务 Guard 封死。
