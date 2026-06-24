from __future__ import annotations

import argparse
import json
from pathlib import Path


REQUIRED = {
    "schema_version", "task_id", "reviewer", "decision", "major_issues",
    "minor_issues", "unsupported_claims", "missing_coverage",
    "required_fixes", "evidence", "reviewed_files", "created_at"
}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(root: Path, task_id: str) -> list[str]:
    queue = load(root / "00-control" / "QUEUE.json")
    task = next((t for t in queue.get("tasks", []) if t.get("task_id") == task_id), None)
    if not task:
        return [f"Unknown task: {task_id}"]
    if not task.get("review_required"):
        return []

    rel = task.get("review_output_file")
    if not rel:
        return ["review_output_file is required"]
    path = root / rel
    if not path.exists():
        return [f"Missing review result: {rel}"]

    try:
        data = load(path)
    except Exception as exc:
        return [f"Invalid review JSON: {exc}"]

    missing = REQUIRED - set(data)
    errors = [f"Missing field: {field}" for field in sorted(missing)]
    if data.get("task_id") != task_id:
        errors.append("task_id mismatch")
    if data.get("decision") not in {"pass", "repair", "blocked"}:
        errors.append("invalid decision")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--require-pass", action="store_true")
    args = parser.parse_args()

    root = Path(args.project_root).expanduser().resolve()
    errors = validate(root, args.task_id)
    if not errors and args.require_pass:
        queue = load(root / "00-control" / "QUEUE.json")
        task = next(t for t in queue["tasks"] if t["task_id"] == args.task_id)
        review = load(root / task["review_output_file"])
        if review["decision"] != "pass":
            errors.append(f"Review decision is {review['decision']}")

    if errors:
        print("REVIEW_GATE_BLOCKED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("REVIEW_GATE_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
