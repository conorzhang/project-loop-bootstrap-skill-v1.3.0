from __future__ import annotations

import argparse
from collections import defaultdict, deque
from pathlib import Path

from common import load_json, ProjectError


REQUIRED_CONTROL = [
    "PROJECT_MANIFEST.json",
    "task-brief.md",
    "GOAL.md",
    "LOOP_PROTOCOL.md",
    "STATE.json",
    "QUEUE.json",
    "BUDGET.json",
    "HEARTBEAT.json",
    "CHECKPOINT.md",
    "COVERAGE.json",
    "QUALITY_GATES.md",
    "REVIEW_POLICY.md",
    "SOURCE_POLICY.md",
    "FINAL_ACCEPTANCE.md",
]


def dependency_cycle(tasks: list[dict]) -> bool:
    ids = {t.get("task_id") for t in tasks}
    indegree = {task_id: 0 for task_id in ids}
    edges = defaultdict(list)

    for task in tasks:
        task_id = task.get("task_id")
        for dep in task.get("depends_on", []):
            if dep not in ids:
                raise ProjectError(f"Unknown dependency {dep} in task {task_id}")
            edges[dep].append(task_id)
            indegree[task_id] += 1

    queue = deque([k for k, v in indegree.items() if v == 0])
    visited = 0
    while queue:
        node = queue.popleft()
        visited += 1
        for nxt in edges[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    return visited != len(ids)


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    control = root / "00-control"

    for name in REQUIRED_CONTROL:
        if not (control / name).exists():
            errors.append(f"Missing control file: {name}")

    if errors:
        return errors

    try:
        manifest = load_json(control / "PROJECT_MANIFEST.json")
        state = load_json(control / "STATE.json")
        queue_data = load_json(control / "QUEUE.json")
        coverage = load_json(control / "COVERAGE.json")
    except ProjectError as exc:
        return [str(exc)]

    project_id = manifest.get("project_id")
    for label, obj in [("STATE", state), ("QUEUE", queue_data), ("COVERAGE", coverage)]:
        if obj.get("project_id") != project_id:
            errors.append(f"{label}.project_id mismatch")

    if manifest.get("loop_driver") != "goal":
        errors.append("loop_driver must be 'goal'")
    if manifest.get("runtime_schema_version") != 2:
        errors.append("runtime_schema_version must be 2")
    if state.get("schema_version") != 2 or "pause_requested" in state:
        errors.append("Legacy STATE schema detected; migrate Runtime")
    if state.get("operational_state") is None:
        errors.append("STATE.operational_state is required")

    tasks = queue_data.get("tasks")
    if not isinstance(tasks, list):
        errors.append("QUEUE.tasks must be a list")
        return errors

    seen = set()
    for task in tasks:
        task_id = task.get("task_id")
        if not task_id:
            errors.append("Task missing task_id")
            continue
        if task_id in seen:
            errors.append(f"Duplicate task_id: {task_id}")
        seen.add(task_id)

        for field in [
            "stage_id", "task_type", "title", "priority", "depends_on", "status",
            "attempts", "max_attempts", "input_files", "output_files",
            "acceptance_criteria", "verification_commands", "review_required",
            "evidence_required", "allowed_write_paths"
        ]:
            if field not in task:
                errors.append(f"Task {task_id} missing field: {field}")

    try:
        if dependency_cycle(tasks):
            errors.append("Task dependency graph contains a cycle")
    except ProjectError as exc:
        errors.append(str(exc))

    current_task = state.get("current_task_id")
    if current_task is not None and current_task not in seen:
        errors.append("STATE.current_task_id does not exist in QUEUE")

    planned = coverage.get("planned_coverage_percent")
    if planned is not None and not (0 <= planned <= 100):
        errors.append("Invalid planned_coverage_percent")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    errors = validate(root)
    if errors:
        print("PROJECT_INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print("PROJECT_VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
