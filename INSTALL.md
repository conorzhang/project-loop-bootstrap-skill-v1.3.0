# 安装

将整个 Skill 目录安装到 Codex Skills 位置，具体目录以当前客户端 `/skills` 和官方文档为准。

新项目初始化后：

1. 在 Codex 中使用 `/hooks` 审核并信任项目 Hook。
2. 运行 `python3 scripts/loopctl.py diagnose`。
3. 运行 Preflight。
4. 启动 Watchdog；默认心跳超时只告警。
5. 执行生成的 `/goal` 命令。

旧项目升级必须运行：

```bash
python3 scripts/migrate_runtime.py --project-root /path/to/project
```

不要只覆盖 Hook 文件；迁移必须同时升级 State schema 并删除旧暂停标志。
