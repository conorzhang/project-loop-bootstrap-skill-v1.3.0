#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from atomic_state import ValidationError, read_json


def detect_cycle(tasks: list[dict]) -> list[str]:
    graph = {task["task_id"]: list(task.get("depends_on", [])) for task in tasks}
    visiting: set[str] = set()
    visited: set[str] = set()
    stack: list[str] = []

    def visit(node: str) -> bool:
        if node in visiting:
            stack.append(node)
            return True
        if node in visited:
            return False
        visiting.add(node)
        for dep in graph.get(node, []):
            if dep not in graph:
                raise ValidationError(f"missing dependency {dep} for {node}")
            if visit(dep):
                stack.append(node)
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    for node in graph:
        if visit(node):
            return list(reversed(stack))
    return []


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, default=Path("00-control/QUEUE.json"))
    args = parser.parse_args()
    queue = read_json(args.queue)
    try:
        cycle = detect_cycle(queue.get("tasks", []))
    except ValidationError as exc:
        print(str(exc))
        return 1
    if cycle:
        print("dependency cycle: " + " -> ".join(cycle))
        return 1
    print("dependencies ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
