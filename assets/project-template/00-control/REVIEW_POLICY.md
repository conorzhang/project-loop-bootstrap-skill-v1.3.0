# Review Policy

Reviewer 与 Worker 职责分离。

Reviewer 输出：

```json
{
  "decision": "pass | repair | blocked",
  "major_issues": [],
  "minor_issues": [],
  "required_fixes": [],
  "evidence": []
}
```

Reviewer 不得直接修改被审查成果。
