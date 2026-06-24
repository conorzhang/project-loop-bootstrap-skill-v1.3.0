# 队列与覆盖矩阵

## 任务

任务不是主题标题，而是一次 Loop Iteration 可以验证完成的工作单元。

必需字段：

- task_id
- stage_id
- task_type
- title
- priority
- depends_on
- status
- attempts
- max_attempts
- input_files
- output_files
- acceptance_criteria
- verification_commands
- review_required
- evidence_required
- allowed_write_paths
- blocker

## 覆盖矩阵

每条需求必须映射到至少一个任务和一个输出文件。

```json
{
  "requirement_id": "REQ-001",
  "summary": "",
  "stage_id": "",
  "task_ids": [],
  "output_files": [],
  "verification_method": "",
  "status": "planned"
}
```

计划覆盖率和实际完成率必须分开。
