from __future__ import annotations

import argparse
from pathlib import Path

from common import load_json


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    control = root / "00-control"

    manifest = load_json(control / "PROJECT_MANIFEST.json")
    state = load_json(control / "STATE.json")
    queue = load_json(control / "QUEUE.json")
    coverage = load_json(control / "COVERAGE.json")
    heartbeat = load_json(control / "HEARTBEAT.json")

    tasks = queue.get("tasks", [])
    completed = sum(1 for t in tasks if t.get("status") == "completed")

    print(f"Project: {manifest.get('project_name')}")
    print(f"Goal status: {state.get('goal_status')}")
    print(f"Operational state: {state.get('operational_state')}")
    print(f"Current stage: {state.get('current_stage')}")
    print(f"Current task: {state.get('current_task_id')}")
    print(f"Tasks: {completed}/{len(tasks)}")
    print(f"Planned coverage: {coverage.get('planned_coverage_percent')}%")
    print(f"Completed coverage: {coverage.get('completed_coverage_percent')}%")
    print(f"Last progress: {heartbeat.get('last_progress_at')}")
    blocker = state.get("blocker") or {}
    pause = state.get("pause") or {}
    print(f"Blocked reason: {blocker.get('reason')}")
    print(f"Pause reason: {pause.get('reason')}")
    print(f"Next action: {state.get('next_action')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
