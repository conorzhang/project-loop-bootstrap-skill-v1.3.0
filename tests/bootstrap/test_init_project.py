import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from init_project import initialize
from common import load_json


class InitProjectTest(unittest.TestCase):
    def test_initialization(self):
        with tempfile.TemporaryDirectory() as td:
            workspace = Path(td)
            task = workspace / "task.md"
            task.write_text("# Task\n\nDo something.\n", encoding="utf-8")
            project = workspace / "project"

            initialize(project, "Test Project", "general", task)

            self.assertTrue((project / "AGENTS.md").exists())
            self.assertTrue((project / "00-control" / "PROJECT_MANIFEST.json").exists())
            self.assertEqual(
                (project / "00-control" / "task-brief.md").read_text(encoding="utf-8"),
                task.read_text(encoding="utf-8")
            )
            manifest = load_json(project / "00-control" / "PROJECT_MANIFEST.json")
            state = load_json(project / "00-control" / "STATE.json")
            self.assertEqual(manifest["project_id"], state["project_id"])
            self.assertEqual(manifest["loop_driver"], "goal")


if __name__ == "__main__":
    unittest.main()
