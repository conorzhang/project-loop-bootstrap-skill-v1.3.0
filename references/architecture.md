# 架构

```text
Bootstrap Skill
└── 安装 Runtime / 初始化 / 恢复 / 迁移 / Preflight

Runtime
├── /goal                    唯一长期驱动
├── STATE + QUEUE            唯一状态与任务源
├── operational_state        工作面开关
├── loopctl.py               始终可访问的控制面
├── Hooks                    业务门禁与上下文注入
├── Reviewer                 独立审查
├── Watchdog                 告警与确定性暂停请求
└── Git Checkpoint           恢复与回滚
```
