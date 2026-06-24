import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from init_project import initialize
from preflight import preflight


class PreflightRuntimeTest(unittest.TestCase):
    def test_preflight_passes_for_minimal_planned_project(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            master = base / "task.md"
            master.write_text("# Task\n", encoding="utf-8")
            project = base / "project"
            initialize(project, "Test", "general", master)

            task = {
                "task_id": "S01-P01",
                "stage_id": "S01",
                "task_type": "plan",
                "title": "Plan",
                "priority": 10,
                "depends_on": [],
                "status": "ready",
                "attempts": 0,
                "max_attempts": 3,
                "input_files": ["00-control/task-brief.md"],
                "output_files": ["01-stage/task.md"],
                "acceptance_criteria": ["file exists"],
                "verification_commands": [],
                "validation_output_file": "00-control/validations/S01-P01.json",
                "review_required": True,
                "review_agent": "runtime_reviewer",
                "review_output_file": "00-control/reviews/S01-P01.json",
                "evidence_required": False,
                "allowed_write_paths": [
                    "01-stage/task.md",
                    "00-control/validations/S01-P01.json",
                    "00-control/reviews/S01-P01.json"
                ],
                "required": True,
                "blocker": None
            }
            queue_path = project / "00-control" / "QUEUE.json"
            queue = json.loads(queue_path.read_text(encoding="utf-8"))
            queue["tasks"] = [task]
            queue_path.write_text(json.dumps(queue), encoding="utf-8")

            state_path = project / "00-control" / "STATE.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["goal_status"] = "ready"
            state["current_stage"] = "S01"
            state["current_task_id"] = "S01-P01"
            state_path.write_text(json.dumps(state), encoding="utf-8")

            coverage_path = project / "00-control" / "COVERAGE.json"
            coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
            coverage["requirements"] = [{
                "requirement_id": "REQ-001",
                "summary": "Task",
                "stage_id": "S01",
                "task_ids": ["S01-P01"],
                "output_files": ["01-stage/task.md"],
                "verification_method": "file exists",
                "status": "planned"
            }]
            coverage["planned_coverage_percent"] = 100
            coverage_path.write_text(json.dumps(coverage), encoding="utf-8")

            self.assertEqual(preflight(project), [])


if __name__ == "__main__":
    unittest.main()
