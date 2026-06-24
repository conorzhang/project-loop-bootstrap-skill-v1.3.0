from pathlib import Path
import json
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from init_project import initialize


def test_skill_contains_template_but_generated_project_does_not_contain_skill():
    assert (ROOT / "assets" / "project-template" / "scripts" / "atomic_state.py").exists()
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        task = base / "task.md"
        task.write_text("# Task\n", encoding="utf-8")
        project = base / "project"
        initialize(project, "demo", "research", task)
        assert (project / ".codex" / "hooks.json").exists()
        assert (project / "scripts" / "atomic_state.py").exists()
        assert not (project / "SKILL.md").exists()
        assert not (project / "references").exists()
        assert not (project / "examples").exists()


def test_manifest_records_skill_and_runtime_versions():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        task = base / "task.md"
        task.write_text("# Task\n", encoding="utf-8")
        project = base / "project"
        initialize(project, "demo", "research", task)
        manifest = json.loads((project / "00-control" / "PROJECT_MANIFEST.json").read_text(encoding="utf-8"))
        assert manifest["bootstrap_skill_version"] == "1.3.0"
        assert manifest["runtime_template_version"] == "1.3.0"
        assert manifest["runtime_schema_version"] == 2


def test_exported_template_does_not_embed_skill():
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "agent-loop-template.zip"
        subprocess.run([sys.executable, str(SCRIPTS / "export_template.py"), "--output", str(target)], check=True)
        with zipfile.ZipFile(target) as zf:
            names = zf.namelist()
        assert any(name.endswith("agent-loop-template/scripts/atomic_state.py") for name in names)
        assert not any(name.endswith("/SKILL.md") for name in names)
        assert not any("/skill/" in name for name in names)


def test_runtime_source_is_single_embedded_template():
    assert not (ROOT / "runtime").exists()
    assert not (ROOT / "assets" / "templates").exists()
    assert (ROOT / "assets" / "project-template" / ".codex" / "hooks" / "stop_gate.py").exists()


def test_exported_template_initializer_is_functional():
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        target = base / "agent-loop-template.zip"
        subprocess.run([sys.executable, str(SCRIPTS / "export_template.py"), "--output", str(target)], check=True)
        with zipfile.ZipFile(target) as zf:
            zf.extractall(base / "unpacked")
        template = base / "unpacked" / "agent-loop-template"
        task = base / "task.md"
        task.write_text("# Task\n", encoding="utf-8")
        project = base / "standalone-project"
        result = subprocess.run([
            sys.executable, str(template / "scripts" / "initialize_project.py"),
            "--project-root", str(project), "--project-name", "standalone",
            "--project-type", "research", "--task-file", str(task)
        ], capture_output=True, text=True)
        assert result.returncode == 0, result.stdout + result.stderr
        assert (project / ".codex" / "hooks.json").exists()
        assert (project / "scripts" / "atomic_state.py").exists()
        assert not (project / "SKILL.md").exists()
