from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "assets" / "project-template" / "scripts"))

from validate_dependencies import detect_cycle


def test_cycle_detected():
    tasks = [
        {"task_id": "a", "depends_on": ["b"]},
        {"task_id": "b", "depends_on": ["a"]},
    ]
    assert detect_cycle(tasks)


def test_no_cycle():
    tasks = [
        {"task_id": "a", "depends_on": []},
        {"task_id": "b", "depends_on": ["a"]},
    ]
    assert detect_cycle(tasks) == []
