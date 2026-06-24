# Loop Protocol

```text
PRECHECK → SELECT → EXECUTE → VERIFY → REVIEW → REPAIR（必要时）→ CHECKPOINT → UPDATE_STATE → END_TURN
```

## 双平面模型

- 工作面：只在 `operational_state=running` 时执行当前原子任务。
- 控制面：在任何非终态下均可执行状态查看、诊断、验证、暂停、阻塞、迁移和恢复。

暂停或阻塞时不得重复尝试业务工具。应执行：

```bash
python3 scripts/loopctl.py diagnose
python3 scripts/loopctl.py resume --reason "operator resume" --reset-transient
```

阻塞状态恢复需额外使用 `--clear-blocker`。恢复项目控制状态后，再由用户执行 `/goal resume`。

Stop Hook 永远不得返回 `decision:block`；它只做完整性门禁，并在暂停状态返回 `continue:false` 结束当前回合。
