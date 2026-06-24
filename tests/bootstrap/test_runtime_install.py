import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from init_project import initialize


class RuntimeInstallTest(unittest.TestCase):
    def test_runtime_components_are_installed(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            task = base / "task.md"
            task.write_text("# Task\n", encoding="utf-8")
            project = base / "project"
            initialize(project, "Test", "general", task)

            self.assertTrue((project / ".codex" / "hooks.json").exists())
            self.assertTrue((project / ".codex" / "hooks" / "stop_gate.py").exists())
            self.assertTrue((project / ".codex" / "agents" / "runtime-reviewer.toml").exists())
            self.assertTrue((project / "scripts" / "watchdog.py").exists())
            self.assertTrue((project / "scripts" / "loopctl.py").exists())
            self.assertTrue((project / "00-control" / "CONTROL_POLICY.md").exists())
            self.assertTrue((project / "00-control" / "WATCHDOG_STATUS.json").exists())
            self.assertTrue((project / "00-control" / "GOAL_COMMAND.txt").exists())

            hooks = json.loads((project / ".codex" / "hooks.json").read_text(encoding="utf-8"))
            stop_text = json.dumps(hooks["hooks"]["Stop"])
            self.assertNotIn('"decision": "block"', stop_text)
            self.assertIn("stop_gate.py", stop_text)

    def test_goal_command_is_within_codex_limit(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            task = base / "task.md"
            task.write_text("# Task\n", encoding="utf-8")
            project = base / "project"
            initialize(project, "Test", "general", task)
            goal = (project / "00-control" / "GOAL_COMMAND.txt").read_text(encoding="utf-8")
            self.assertLessEqual(len(goal), 4000)


if __name__ == "__main__":
    unittest.main()
