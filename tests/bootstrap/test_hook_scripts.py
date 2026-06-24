import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from init_project import initialize


class HookScriptTest(unittest.TestCase):
    def test_session_start_outputs_valid_json(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            master = base / "task.md"
            master.write_text("# Task\n", encoding="utf-8")
            project = base / "project"
            initialize(project, "Test", "general", master)

            script = project / ".codex" / "hooks" / "session_start.py"
            payload = {
                "session_id": "s1",
                "cwd": str(project),
                "hook_event_name": "SessionStart",
                "source": "startup"
            }
            result = subprocess.run(
                [sys.executable, str(script)],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                cwd=project
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            output = json.loads(result.stdout)
            self.assertTrue(output["continue"])
            self.assertEqual(
                output["hookSpecificOutput"]["hookEventName"],
                "SessionStart"
            )


if __name__ == "__main__":
    unittest.main()
