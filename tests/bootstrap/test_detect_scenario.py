import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from detect_scenario import detect


class DetectScenarioTest(unittest.TestCase):
    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(detect(Path(td)), "EMPTY_DIRECTORY")

    def test_non_loop_directory(self):
        with tempfile.TemporaryDirectory() as td:
            Path(td, "file.txt").write_text("x", encoding="utf-8")
            self.assertEqual(detect(Path(td)), "NON_LOOP_DIRECTORY")

    def test_active_project(self):
        with tempfile.TemporaryDirectory() as td:
            control = Path(td) / "00-control"
            control.mkdir()
            (control / "PROJECT_MANIFEST.json").write_text(
                json.dumps({"loop_driver": "goal"}), encoding="utf-8")
            (control / "STATE.json").write_text(
                json.dumps({"goal_status": "active"}), encoding="utf-8")
            (control / "QUEUE.json").write_text(
                json.dumps({"tasks": []}), encoding="utf-8")
            self.assertEqual(detect(Path(td)), "ACTIVE_LOOP_PROJECT")


if __name__ == "__main__":
    unittest.main()
