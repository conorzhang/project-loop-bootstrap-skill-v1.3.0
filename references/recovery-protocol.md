# 恢复协议

1. 运行 `loopctl diagnose`。
2. 若为旧 schema，先 `loopctl migrate-legacy` 或使用 Skill 的 `migrate_runtime.py`。
3. 校验 State、Queue、Checkpoint、当前任务输出、验证与 Reviewer 文件。
4. 暂停状态执行 `loopctl resume --reason ...`。
5. 阻塞状态确认原因解决后执行 `loopctl resume --clear-blocker --reason ...`。
6. 最后由用户执行 `/goal resume`。

禁止只点击 Goal 继续按钮而不先恢复项目控制状态。
