# 运行期组件

## Hook

项目初始化时安装到：

```text
.codex/hooks.json
.codex/hooks/*.py
```

Hook 只做状态注入、工具调用前后门禁、压缩检查点、Reviewer 结果校验和回合完整性检查。Stop Hook 永远不得返回 `decision: "block"`，因为该返回值会创建新的 continuation。

## Watchdog

安装到：

```text
scripts/watchdog.py
00-control/WATCHDOG.json
```

Watchdog 在 Codex 进程外运行。默认只创建 `PAUSE_REQUESTED`、更新阻塞状态并记录诊断，不修改业务成果，不自动杀进程。

## Reviewer

安装为 project-scoped custom agents：

```text
.codex/agents/runtime-reviewer.toml
.codex/agents/evidence-reviewer.toml
.codex/agents/final-reviewer.toml
```

Reviewer 只写结构化评审文件，不直接修改被审查成果。

## Goal command

项目初始化时从独立模板渲染：

```text
00-control/GOAL_COMMAND.txt
00-control/GOAL_RESUME_COMMAND.txt
```

`/goal` 只运行已安装的基础设施，不负责建设基础设施。
