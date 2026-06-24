from __future__ import annotations

import argparse
import shutil
import tempfile
import zipfile
from pathlib import Path

from template_paths import PROJECT_TEMPLATE

STANDALONE_INITIALIZER = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

TEMPLATE_ROOT = Path(__file__).resolve().parents[1]


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def render(path: Path, values: dict[str, str]) -> str:
    text = path.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def ensure_empty(root: Path) -> None:
    if root.exists() and any(root.iterdir()):
        raise RuntimeError(f"Target directory is not empty: {root}")
    root.mkdir(parents=True, exist_ok=True)


def initialize(project_root: Path, project_name: str, project_type: str, task_file: Path) -> None:
    root = project_root.expanduser().resolve()
    ensure_empty(root)
    if not task_file.exists():
        raise RuntimeError(f"Task file not found: {task_file}")

    for path in [root / "00-control" / "locks", root / "00-control" / "reviews", root / "00-control" / "validations", root / "scripts", root / "shared", root / "output"]:
        path.mkdir(parents=True, exist_ok=True)

    version = (TEMPLATE_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    project_id = f"prj-{uuid.uuid4().hex[:12]}"
    run_id = f"run-{uuid.uuid4().hex[:12]}"
    created = now()
    values = {
        "PROJECT_ID": project_id, "RUN_ID": run_id,
        "PROJECT_NAME": project_name, "PROJECT_TYPE": project_type,
        "TEMPLATE_VERSION": version, "RUNTIME_TEMPLATE_VERSION": version,
        "PROJECT_ROOT": str(root), "CREATED_AT": created,
        "OUTCOME": "由项目初始化阶段根据完整任务生成。",
        "VERIFICATION_SURFACE": "由项目初始化阶段根据交付物和验收条件生成。",
        "FINAL_COMPLETION": "只有 scripts/final_gate.py 返回退出码 0 才允许完成。",
        "PYTHON_COMMAND": "python3", "PYTHON_COMMAND_WINDOWS": "py -3",
        "PROJECT_ROOT_WINDOWS": str(root).replace("\\", "\\\\").replace("/", "\\\\"),
        "GOAL_FILE": "00-control/GOAL.md", "STATE_FILE": "00-control/STATE.json",
        "QUEUE_FILE": "00-control/QUEUE.json", "TASK_BRIEF_FILE": "00-control/task-brief.md",
        "COVERAGE_FILE": "00-control/COVERAGE.json",
        "FINAL_GATE_COMMAND": 'python3 scripts/final_gate.py --project-root "."',
    }

    control = TEMPLATE_ROOT / "control-templates"
    mapping = {
        "AGENTS.template.md": root / "AGENTS.md",
        "PROJECT_MANIFEST.json.tpl": root / "00-control" / "PROJECT_MANIFEST.json",
        "STATE.json.tpl": root / "00-control" / "STATE.json",
        "QUEUE.json.tpl": root / "00-control" / "QUEUE.json",
        "COVERAGE.json.tpl": root / "00-control" / "COVERAGE.json",
        "BUDGET.json.tpl": root / "00-control" / "BUDGET.json",
        "HEARTBEAT.json.tpl": root / "00-control" / "HEARTBEAT.json",
        "GOAL.md.tpl": root / "00-control" / "GOAL.md",
        "LOOP_PROTOCOL.md": root / "00-control" / "LOOP_PROTOCOL.md",
        "QUALITY_GATES.md": root / "00-control" / "QUALITY_GATES.md",
        "REVIEW_POLICY.md": root / "00-control" / "REVIEW_POLICY.md",
        "SOURCE_POLICY.md": root / "00-control" / "SOURCE_POLICY.md",
        "FINAL_ACCEPTANCE.md.tpl": root / "00-control" / "FINAL_ACCEPTANCE.md",
        "CHECKPOINT.md.tpl": root / "00-control" / "CHECKPOINT.md",
        "BLOCKER.md.tpl": root / "00-control" / "BLOCKER.md",
        "CONTROL_POLICY.md": root / "00-control" / "CONTROL_POLICY.md",
        "WATCHDOG.json.tpl": root / "00-control" / "WATCHDOG.json",
        "WATCHDOG_STATUS.json.tpl": root / "00-control" / "WATCHDOG_STATUS.json",
    }
    for name, target in mapping.items():
        source = TEMPLATE_ROOT / name if name == "AGENTS.template.md" else control / name
        atomic_write(target, render(source, values))

    atomic_write(root / "00-control" / "task-brief.md", task_file.read_text(encoding="utf-8"))
    atomic_write(root / "00-control" / "events.jsonl", "")
    atomic_write(root / "00-control" / "failures.jsonl", "")
    shutil.copytree(TEMPLATE_ROOT / "scripts", root / "scripts", dirs_exist_ok=True, ignore=shutil.ignore_patterns("initialize_project.py", "__pycache__", "*.pyc"))
    shutil.copytree(TEMPLATE_ROOT / "schemas", root / "00-control" / "schemas", dirs_exist_ok=True)
    shutil.copytree(TEMPLATE_ROOT / "task-templates", root / "00-control" / "task-templates", dirs_exist_ok=True)

    (root / ".codex" / "hooks").mkdir(parents=True, exist_ok=True)
    (root / ".codex" / "agents").mkdir(parents=True, exist_ok=True)
    for p in (TEMPLATE_ROOT / ".codex" / "hooks").glob("*.py"):
        shutil.copy2(p, root / ".codex" / "hooks" / p.name)
    for p in (TEMPLATE_ROOT / ".codex" / "agents").glob("*.tpl"):
        shutil.copy2(p, root / ".codex" / "agents" / p.name.removesuffix(".tpl"))
    hooks = json.loads(render(TEMPLATE_ROOT / ".codex" / "hooks.json.tpl", values))
    hooks["_generated_by"] = f"agent-loop-template {version}"
    atomic_write(root / ".codex" / "hooks.json", json.dumps(hooks, ensure_ascii=False, indent=2) + "\n")
    atomic_write(root / ".codex" / "config.toml", render(TEMPLATE_ROOT / ".codex" / "config.toml.tpl", values))
    for name in ["GOAL_COMMAND.txt.tpl", "GOAL_RESUME_COMMAND.txt.tpl", "WATCHDOG_COMMAND.txt.tpl"]:
        atomic_write(root / "00-control" / name.removesuffix(".tpl"), render(TEMPLATE_ROOT / "command-templates" / name, values))
    print("STANDALONE_LOOP_TEMPLATE_READY")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--project-name", required=True)
    parser.add_argument("--project-type", default="general")
    parser.add_argument("--task-file", required=True)
    args = parser.parse_args()
    initialize(Path(args.project_root), args.project_name, args.project_type, Path(args.task_file).expanduser().resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def export(output: Path) -> Path:
    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "agent-loop-template"
        root.mkdir()
        shutil.copy2(PROJECT_TEMPLATE / "VERSION", root / "VERSION")
        shutil.copy2(PROJECT_TEMPLATE / "README.md", root / "README.md")
        shutil.copy2(PROJECT_TEMPLATE / "00-control" / "AGENTS.md.tpl", root / "AGENTS.template.md")
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache")
        shutil.copytree(PROJECT_TEMPLATE / ".codex", root / ".codex", ignore=ignore)
        shutil.copytree(PROJECT_TEMPLATE / "00-control", root / "control-templates", ignore=ignore)
        (root / "control-templates" / "AGENTS.md.tpl").unlink(missing_ok=True)
        shutil.copytree(PROJECT_TEMPLATE / "scripts", root / "scripts", ignore=ignore)
        shutil.copytree(PROJECT_TEMPLATE / "task-templates", root / "task-templates", ignore=ignore)
        shutil.copytree(PROJECT_TEMPLATE / "schemas", root / "schemas", ignore=ignore)
        shutil.copytree(PROJECT_TEMPLATE / "command-templates", root / "command-templates", ignore=ignore)
        # Include a self-contained standalone initializer, but never include the Bootstrap Skill itself.
        (root / "scripts" / "initialize_project.py").write_text(STANDALONE_INITIALIZER, encoding="utf-8")
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in root.rglob("*"):
                if p.is_file(): zf.write(p, p.relative_to(root.parent))
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(export(Path(args.output)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
