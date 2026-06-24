恢复顺序：

1. 先在终端执行：
   `python3 scripts/loopctl.py diagnose`
2. 暂停状态执行：
   `python3 scripts/loopctl.py resume --reason "operator resume" --reset-transient`
3. 阻塞状态在确认原因已解决后执行：
   `python3 scripts/loopctl.py resume --reason "blocker resolved" --clear-blocker --reset-transient`
4. 再在 Codex 中执行：
   `/goal resume`

恢复后重新读取 {{GOAL_FILE}}、{{STATE_FILE}}、{{QUEUE_FILE}}、CHECKPOINT、RECOVERY_REPORT 和当前任务文件。不得重新初始化、重建队列或重复已验证任务。
