from pathlib import Path
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from init_project import initialize


def test_migration_preserves_dynamic_state():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        task = base / "task.md"
        task.write_text("# Task\n", encoding="utf-8")
        project = base / "project"
        initialize(project, "demo", "research", task)
        state_path = project / "00-control" / "STATE.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["iteration"] = 77
        state_path.write_text(json.dumps(state), encoding="utf-8")
        subprocess.run([sys.executable, str(SCRIPTS / "migrate_runtime.py"), "--project-root", str(project)], check=True)
        after = json.loads(state_path.read_text(encoding="utf-8"))
        assert after["iteration"] == 77
        assert (project / "00-control" / "MIGRATION_REPORT.md").exists()


def test_migration_converts_legacy_pause_without_losing_position():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        task = base / "task.md"
        task.write_text("# Task\n", encoding="utf-8")
        project = base / "project"
        initialize(project, "demo", "research", task)
        state_path = project / "00-control" / "STATE.json"
        current = json.loads(state_path.read_text(encoding="utf-8"))
        legacy = {
            "schema_version": 1,
            "project_id": current["project_id"],
            "run_id": current["run_id"],
            "goal_status": "active",
            "current_stage": "S02",
            "current_task_id": "S02-W06",
            "current_phase": "review",
            "iteration": 9,
            "stage_iteration": 3,
            "task_attempt": 1,
            "repair_attempt": 0,
            "consecutive_failures": 0,
            "no_progress_count": 0,
            "last_failure_signature": None,
            "last_progress_fingerprint": None,
            "last_checkpoint": None,
            "last_completed_task": "S02-V05",
            "pause_requested": True,
            "blocked_reason": None,
            "next_action": "Review S02-W06",
            "updated_at": "2026-01-01T00:00:00+00:00"
        }
        state_path.write_text(json.dumps(legacy), encoding="utf-8")
        (project / "00-control" / "PAUSE_REQUESTED").write_text("legacy", encoding="utf-8")
        subprocess.run([sys.executable, str(SCRIPTS / "migrate_runtime.py"), "--project-root", str(project)], check=True)
        after = json.loads(state_path.read_text(encoding="utf-8"))
        assert after["schema_version"] == 2
        assert after["operational_state"] == "paused"
        assert after["current_task_id"] == "S02-W06"
        assert after["current_phase"] == "review"
        assert not (project / "00-control" / "PAUSE_REQUESTED").exists()
