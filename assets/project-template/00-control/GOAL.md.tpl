# Goal

## Outcome

{{OUTCOME}}

## Verification Surface

{{VERIFICATION_SURFACE}}

## Constraints

- 不得跳过状态机。
- 不得虚构完成状态。
- 不得在缺少证据或验证时标记完成。
- 每轮只处理一个原子任务。

## Boundaries

- 只在项目根目录内写入。
- 不删除用户原始资料。
- 不执行未授权的外部发布或破坏性操作。

## Iteration Policy

每次 continuation 只执行一次原子 Loop Iteration。

## Blocked Stop Condition

遇到权限缺失、关键输入缺失、重复失败、连续无进展、状态异常或预算超限时，进入阻塞并停止实质性工作。

## Final Completion Condition

{{FINAL_COMPLETION}}
