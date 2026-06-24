import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from init_project import initialize
from recover_project import infer_position
from common import load_json, write_json


class RecoverProjectTest(unittest.TestCase):
    def test_not_started(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            task = base / "task.md"
            task.write_text("# Task\n", encoding="utf-8")
            project = base / "project"
            initialize(project, "Test", "general", task)
            position, action = infer_position(project)
            self.assertEqual(position, "not_started")


if __name__ == "__main__":
    unittest.main()
