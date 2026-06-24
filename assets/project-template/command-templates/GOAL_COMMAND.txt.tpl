/goal 完成 {{GOAL_FILE}} 定义的项目目标。

唯一状态源：{{STATE_FILE}}、{{QUEUE_FILE}}、{{TASK_BRIEF_FILE}}、{{COVERAGE_FILE}}。
每次 continuation 只执行一个原子任务：PRECHECK → SELECT → EXECUTE → VERIFY → REVIEW → REPAIR（必要时）→ CHECKPOINT → UPDATE_STATE → END_TURN。

强制规则：
1. 只有 operational_state=running 时执行业务任务。
2. 暂停或阻塞时不得重复尝试业务工具；改用 `python3 scripts/loopctl.py diagnose`，等待用户管理 Goal。
3. 控制面必须始终可访问；不得用 Guard 阻止 loopctl、验证器和只读诊断。
4. Stop Hook 不得返回 decision:block，不得创建 continuation。
5. Watchdog 的心跳与进度超时默认只告警；确定性熔断才请求项目暂停。
6. 项目状态恢复后，必须由用户执行 `/goal resume`；Agent 不得自行反复续跑。
7. 只有 {{FINAL_GATE_COMMAND}} 返回 0 才允许项目 completed。
