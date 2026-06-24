# 新线程、恢复已有项目

使用 `project-loop-bootstrap` Skill 恢复当前项目。

不要重新初始化，不要重建队列，不要从头执行。

读取磁盘状态、Checkpoint、Heartbeat、当前任务文件和 Git 状态，恢复到最后一个一致位置。

完成后只输出 `RECOVERY_READY`、当前任务、恢复位置和 `/goal resume`。
