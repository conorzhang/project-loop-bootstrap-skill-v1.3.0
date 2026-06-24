import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "runtime" / "scripts"))

from init_project import initialize
from review_gate import validate


class ReviewGateTest(unittest.TestCase):
    def test_valid_review_result(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            master = base / "task.md"
            master.write_text("# Task\n", encoding="utf-8")
            project = base / "project"
            initialize(project, "Test", "general", master)

            queue_path = project / "00-control" / "QUEUE.json"
            queue = json.loads(queue_path.read_text(encoding="utf-8"))
            queue["tasks"] = [{
                "task_id": "S01-D01",
                "stage_id": "S01",
                "task_type": "draft",
                "title": "Draft",
                "priority": 1,
                "depends_on": [],
                "status": "in_progress",
                "attempts": 0,
                "max_attempts": 3,
                "input_files": [],
                "output_files": ["output.md"],
                "acceptance_criteria": ["exists"],
                "verification_commands": [],
                "validation_output_file": "00-control/validations/S01-D01.json",
                "review_required": True,
                "review_agent": "runtime_reviewer",
                "review_output_file": "00-control/reviews/S01-D01.json",
                "evidence_required": False,
                "allowed_write_paths": ["output.md", "00-control/reviews/S01-D01.json"],
                "required": True,
                "blocker": None
            }]
            queue_path.write_text(json.dumps(queue), encoding="utf-8")

            review_path = project / "00-control" / "reviews" / "S01-D01.json"
            review_path.write_text(json.dumps({
                "schema_version": 1,
                "task_id": "S01-D01",
                "reviewer": "runtime_reviewer",
                "decision": "pass",
                "major_issues": [],
                "minor_issues": [],
                "unsupported_claims": [],
                "missing_coverage": [],
                "required_fixes": [],
                "evidence": [],
                "reviewed_files": ["output.md"],
                "created_at": "2026-06-23T00:00:00+00:00"
            }), encoding="utf-8")

            self.assertEqual(validate(project, "S01-D01"), [])


if __name__ == "__main__":
    unittest.main()
