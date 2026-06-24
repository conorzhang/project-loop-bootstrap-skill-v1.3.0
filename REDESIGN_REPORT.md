# Loop Runtime 1.3.0 重设计报告

## 问题根因

旧版使用 `pause_requested` 与 `PAUSE_REQUESTED` 作为全局门禁。Guard 在检测到暂停后拒绝所有工具操作，导致以下恢复操作也被拒绝：状态读取、验证、更新 Goal、清除暂停和恢复审计。`/goal` 仍保持活动时，会反复创建新轮次并持续撞击同一个 Guard。

## 新设计

### 双平面状态机

- 工作面：仅在 `operational_state=running` 时开放业务操作。
- 控制面：暂停、阻塞、恢复中始终开放，只允许确定性的诊断、验证和状态转换。

### 单一状态源

- 只使用 `00-control/STATE.json`。
- `PAUSE_REQUESTED` 仅作为旧版迁移输入，不再生成，也不再参与运行时判断。

### 控制 CLI

新增 `scripts/loopctl.py`：

- `status`
- `diagnose`
- `validate`
- `pause`
- `acknowledge-pause`
- `resume`
- `block`
- `migrate-legacy`

所有状态转换通过原子写入和控制锁完成。

### Hook 行为

- `PreToolUse`：暂停时拒绝业务写入，但允许 `loopctl.py`、验证脚本和只读命令。
- `Stop`：暂停时返回 `continue:false`，绝不返回 `decision:block`，因此不会自行创建 continuation。
- 无效状态按 fail-closed 进入 control-only，而不是放行业务写入。

### Watchdog 行为

- stale heartbeat 与 stale progress 默认只告警。
- 无进展计数、重复失败和陈旧锁可请求项目暂停。
- 状态损坏返回 halt 诊断，不尝试写入损坏的状态。
- 诊断写入 `WATCHDOG_STATUS.json`，相同诊断不重复刷屏。

### 两段式恢复

```text
loopctl diagnose
→ loopctl resume
→ /goal resume
```

项目控制状态和 Codex Goal 状态不再混为一体。

## 兼容与迁移

`migrate_runtime.py` 会：

1. 备份 `.codex/`、`scripts/` 和关键控制文件。
2. 安装 Runtime 1.3.0。
3. 将 state schema v1 转换为 schema v2。
4. 保留当前阶段、任务、阶段步骤和迭代计数。
5. 删除旧 `PAUSE_REQUESTED` 标志。
6. 生成迁移报告。
