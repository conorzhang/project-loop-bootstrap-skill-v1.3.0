#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(root: Path) -> list[str]:
    control = root / "00-control"
    state = load(control / "STATE.json")
    queue = load(control / "QUEUE.json")
    coverage = load(control / "COVERAGE.json")
    manifest = load(control / "PROJECT_MANIFEST.json")
    errors: list[str] = []

    if state.get("schema_version") != 2 or "pause_requested" in state:
        errors.append("legacy state schema")
    if state.get("goal_status") in {"blocked", "budget_exhausted"}:
        errors.append(f"goal_status={state.get('goal_status')}")
    if state.get("operational_state") not in {"running", "final_audit", "completed"}:
        errors.append(f"operational_state={state.get('operational_state')}")

    for task in queue.get("tasks", []):
        required = task.get("required", task.get("status") != "skipped")
        if required and task.get("status") != "completed":
            errors.append(f"Required task not completed: {task.get('task_id')}")
        if task.get("status") == "completed":
            for rel in task.get("output_files", []):
                path = root / rel
                if not path.exists() or not path.is_file() or path.stat().st_size == 0:
                    errors.append(f"Completed task has missing/empty output: {task.get('task_id')} -> {rel}")
            validation_file = task.get("validation_output_file")
            if validation_file:
                p = root / validation_file
                if not p.exists() or p.stat().st_size == 0:
                    errors.append(f"Completed task missing validation: {task.get('task_id')}")
            if task.get("review_required"):
                review_file = task.get("review_output_file")
                if not review_file or not (root / review_file).exists():
                    errors.append(f"Completed task missing review: {task.get('task_id')}")
                else:
                    try:
                        review = load(root / review_file)
                        if review.get("decision", review.get("result")) != "pass":
                            errors.append(f"Completed task review is not pass: {task.get('task_id')}")
                    except Exception:
                        errors.append(f"Completed task has invalid review JSON: {task.get('task_id')}")

    # Support both the requirement-centric and output-centric coverage schemas.
    if "completed_coverage_percent" in coverage:
        if coverage.get("completed_coverage_percent") != 100:
            errors.append("completed_coverage_percent must be 100")
    else:
        missing_outputs = set(coverage.get("required_outputs", [])) - set(coverage.get("completed_outputs", []))
        missing_criteria = set(coverage.get("required_acceptance_criteria", [])) - set(coverage.get("satisfied_acceptance_criteria", []))
        if missing_outputs:
            errors.append("Coverage missing outputs: " + ", ".join(sorted(missing_outputs)))
        if missing_criteria:
            errors.append("Coverage missing acceptance criteria: " + ", ".join(sorted(missing_criteria)))
        if coverage.get("open_gaps"):
            errors.append("Coverage has open_gaps")

    for rel in manifest.get("final_output_files", []):
        path = root / rel
        if not path.exists() or not path.is_file() or path.stat().st_size == 0:
            errors.append(f"Missing final output: {rel}")

    checkpoint = control / "CHECKPOINT.md"
    if not checkpoint.exists() or checkpoint.stat().st_size == 0:
        errors.append("Missing final checkpoint")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=".")
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    errors = check(root)
    if errors:
        print("FINAL_GATE_BLOCKED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("FINAL_GATE_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
