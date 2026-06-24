import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from init_project import initialize
from validate_project import validate
from common import load_json, write_json


class ValidateProjectTest(unittest.TestCase):
    def build_project(self, base: Path) -> Path:
        task = base / "task.md"
        task.write_text("# Task\n", encoding="utf-8")
        project = base / "project"
        initialize(project, "Test", "general", task)
        return project

    def test_skeleton_valid(self):
        with tempfile.TemporaryDirectory() as td:
            project = self.build_project(Path(td))
            self.assertEqual(validate(project), [])

    def test_cycle_detected(self):
        with tempfile.TemporaryDirectory() as td:
            project = self.build_project(Path(td))
            queue_path = project / "00-control" / "QUEUE.json"
            queue = load_json(queue_path)
            queue["tasks"] = [
                {
                    "task_id": "A", "stage_id": "S1", "task_type": "work",
                    "title": "A", "priority": 1, "depends_on": ["B"],
                    "status": "pending", "attempts": 0, "max_attempts": 3,
                    "input_files": [], "output_files": ["a.md"],
                    "acceptance_criteria": ["exists"], "verification_commands": [],
                    "review_required": True, "evidence_required": False,
                    "allowed_write_paths": ["a.md"], "blocker": None
                },
                {
                    "task_id": "B", "stage_id": "S1", "task_type": "work",
                    "title": "B", "priority": 1, "depends_on": ["A"],
                    "status": "pending", "attempts": 0, "max_attempts": 3,
                    "input_files": [], "output_files": ["b.md"],
                    "acceptance_criteria": ["exists"], "verification_commands": [],
                    "review_required": True, "evidence_required": False,
                    "allowed_write_paths": ["b.md"], "blocker": None
                }
            ]
            write_json(queue_path, queue)
            errors = validate(project)
            self.assertTrue(any("cycle" in e.lower() for e in errors))


if __name__ == "__main__":
    unittest.main()
