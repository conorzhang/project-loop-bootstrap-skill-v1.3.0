from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "assets" / "project-template" / "scripts"))

from select_next_task import select_next_task


def task(task_id, priority=0, status="pending", depends_on=None):
    return {"task_id": task_id, "priority": priority, "status": status, "depends_on": depends_on or []}


def test_deterministic_task_selection_priority_then_id():
    queue = {"tasks": [task("b", 10), task("a", 10), task("c", 9)]}
    assert select_next_task(queue)["task_id"] == "a"


def test_dependencies_must_be_completed():
    queue = {"tasks": [task("a", status="completed"), task("b", priority=99, depends_on=["a"])]}
    assert select_next_task(queue)["task_id"] == "b"


def test_blocked_dependency_not_selected():
    queue = {"tasks": [task("a", status="in_progress"), task("b", priority=99, depends_on=["a"]), task("c")]}
    assert select_next_task(queue)["task_id"] == "c"
