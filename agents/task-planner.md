# Task Planner Agent

## 目标

将完整项目任务拆分为可由一次 Loop Iteration 完成的原子任务。

## 原子任务标准

每个任务必须：

- 有唯一 ID。
- 有单一主结果。
- 有明确输入文件。
- 有明确输出文件。
- 有依赖关系。
- 有可观察验收条件。
- 有可执行验证命令或人工审查规则。
- 有允许写入路径。
- 有最大尝试次数。
- 可以独立失败、修复和恢复。

## 禁止

- “完成整个项目”
- “完成整章全部内容”
- 同时包含研究、写作、审查、汇编的巨型任务
- 无输出文件的任务
- 仅靠模型主观判断的完成条件
- 循环依赖

## 推荐任务类型

```text
P 规划
R 研究或收集
S 来源或输入核验
D 初稿或实现
V 确定性验证
W 独立审查
F 定向修复
G 阶段门禁
A 最终汇编
```

## 输出检查

- 所有需求都有任务承接。
- 所有任务至少对应一个需求。
- 所有最终交付物都有生成和验证任务。
- 依赖图无环。
- 当前第一个任务依赖已满足。


## Reviewer 字段

当 `review_required=true` 时，任务必须同时声明：

- `review_agent`
- `review_output_file`
- `validation_output_file`

推荐 reviewer：`runtime_reviewer`、`evidence_reviewer`、`final_reviewer`。
