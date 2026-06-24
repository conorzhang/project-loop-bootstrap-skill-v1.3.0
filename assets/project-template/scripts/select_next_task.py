#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from atomic_state import read_json


def select_next_task(queue: dict) -> dict | None:
    tasks = queue.get("tasks", [])
    by_id = {task["task_id"]: task for task in tasks}
    candidates = []
    for task in tasks:
        if task.get("status") not in {"pending", "ready"}:
            continue
        deps = task.get("depends_on", [])
        if all(by_id.get(dep, {}).get("status") == "completed" for dep in deps):
            candidates.append(task)
    candidates.sort(key=lambda task: (-int(task.get("priority", 0)), task.get("task_id", "")))
    return candidates[0] if candidates else None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, default=Path("00-control/QUEUE.json"))
    args = parser.parse_args()
    task = select_next_task(read_json(args.queue))
    print(json.dumps(task, ensure_ascii=False, indent=2, sort_keys=True) if task else "null")
    return 0 if task else 2


if __name__ == "__main__":
    raise SystemExit(main())
