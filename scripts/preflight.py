from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from common import load_json
from validate_project import validate


def run_script(script: Path, root: Path) -> list[str]:
    result = subprocess.run(
        [sys.executable, str(script), "--project-root", str(root)],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        return []
    output = (result.stdout + result.stderr).strip()
    return [line.removeprefix("- ").strip() for line in output.splitlines() if line.startswith("- ")] or [output]


def preflight(root: Path) -> list[str]:
    errors = validate(root)
    if errors:
        return errors

    control = root / "00-control"
    manifest = load_json(control / "PROJECT_MANIFEST.json")
    state = load_json(control / "STATE.json")
    queue = load_json(control / "QUEUE.json")
    coverage = load_json(control / "COVERAGE.json")

    if manifest.get("loop_driver") != "goal":
        errors.append("loop_driver must be goal")
    tasks = queue.get("tasks", [])
    if not tasks:
        errors.append("QUEUE has no tasks")
    for task in tasks:
        task_id = task.get("task_id", "<unknown>")
        for field in ("output_files", "acceptance_criteria", "allowed_write_paths"):
            if not task.get(field):
                errors.append(f"{task_id}: {field} is empty")
        if task.get("review_required"):
            if not task.get("review_agent"):
                errors.append(f"{task_id}: review_agent is required")
            if not task.get("review_output_file"):
                errors.append(f"{task_id}: review_output_file is required")
        if task.get("max_attempts", 0) < 1:
            errors.append(f"{task_id}: invalid max_attempts")

    if coverage.get("planned_coverage_percent") != 100:
        errors.append("planned_coverage_percent must be 100")
    if state.get("goal_status") not in {"ready", "active"}:
        errors.append("STATE.goal_status must be ready or active")
    if state.get("operational_state") not in {"running", "initializing"}:
        errors.append("STATE.operational_state must be running or initializing before start")
    if state.get("current_task_id") is None:
        errors.append("STATE.current_task_id is missing")
    if state.get("schema_version") != 2 or "pause_requested" in state:
        errors.append("Legacy state detected; migrate Runtime before preflight")
    if (control / "PAUSE_REQUESTED").exists() or (root / "PAUSE_REQUESTED").exists():
        errors.append("Legacy PAUSE_REQUESTED marker exists; run loopctl migrate-legacy")

    skill_scripts = Path(__file__).resolve().parent
    errors.extend(run_script(skill_scripts / "validate_hooks.py", root))
    errors.extend(run_script(skill_scripts / "validate_reviewers.py", root))
    errors.extend(run_script(root / "scripts" / "validate_runtime.py", root))

    goal_command = control / "GOAL_COMMAND.txt"
    if goal_command.exists() and len(goal_command.read_text(encoding="utf-8")) > 4000:
        errors.append("GOAL_COMMAND.txt exceeds the /goal objective limit")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    errors = preflight(root)
    report = root / "00-control" / "PRE_FLIGHT_REPORT.md"
    if errors:
        report.write_text(
            "# Pre-flight Report\n\nStatus: BLOCKED\n\n" +
            "\n".join(f"- {e}" for e in errors) + "\n",
            encoding="utf-8"
        )
        print("PRE_FLIGHT_BLOCKED")
        for error in errors:
            print(f"- {error}")
        return 1
    report.write_text(
        "# Pre-flight Report\n\n"
        "Status: PASS\n\n"
        "- Deterministic project checks passed.\n"
        "- Hook configuration passed static validation.\n"
        "- Reviewer agent files passed static validation.\n"
        "- Runtime installation passed validation.\n"
        "- User must still trust the project and review changed hooks with `/hooks`.\n",
        encoding="utf-8"
    )
    print("PRE_FLIGHT_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
