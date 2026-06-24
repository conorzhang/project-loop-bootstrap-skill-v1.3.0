from __future__ import annotations

import argparse
import json
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from atomic_io import atomic_write_text
from detect_scenario import detect
from install_runtime import install as install_runtime
from template_paths import CONTROL_TEMPLATES, PROJECT_TEMPLATE


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def render(path: Path, values: dict[str, str]) -> str:
    text = path.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def initialize(root: Path, project_name: str, project_type: str, task_file: Path) -> None:
    scenario = detect(root) if root.exists() else "MISSING_DIRECTORY"
    if scenario not in {"MISSING_DIRECTORY", "EMPTY_DIRECTORY"}:
        raise RuntimeError(f"Unsafe target directory: {root} ({scenario})")
    if not task_file.exists() or not task_file.is_file():
        raise RuntimeError(f"Task file not found: {task_file}")

    root.mkdir(parents=True, exist_ok=True)
    for path in (
        root / "00-control" / "locks", root / "00-control" / "reviews",
        root / "00-control" / "validations", root / "shared",
        root / "output", root / "scripts"
    ):
        path.mkdir(parents=True, exist_ok=True)

    project_id = f"prj-{uuid.uuid4().hex[:12]}"
    run_id = f"run-{uuid.uuid4().hex[:12]}"
    created = now()
    skill_version = (SCRIPT_DIR.parent / "VERSION").read_text(encoding="utf-8").strip()
    runtime_version = (PROJECT_TEMPLATE / "VERSION").read_text(encoding="utf-8").strip()
    values = {
        "PROJECT_ID": project_id, "RUN_ID": run_id,
        "PROJECT_NAME": project_name, "PROJECT_TYPE": project_type,
        "TEMPLATE_VERSION": skill_version,
        "RUNTIME_TEMPLATE_VERSION": runtime_version,
        "PROJECT_ROOT": str(root.resolve()), "CREATED_AT": created,
        "OUTCOME": "由项目初始化阶段根据完整任务生成。",
        "VERIFICATION_SURFACE": "由项目初始化阶段根据交付物和验收条件生成。",
        "FINAL_COMPLETION": "只有 scripts/final_gate.py 返回退出码 0 才允许完成。"
    }

    mapping = {
        "AGENTS.md.tpl": root / "AGENTS.md",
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
    }
    for source_name, target in mapping.items():
        atomic_write_text(target, render(CONTROL_TEMPLATES / source_name, values))

    atomic_write_text(root / "00-control" / "task-brief.md", task_file.read_text(encoding="utf-8"))
    atomic_write_text(root / "00-control" / "events.jsonl", "")
    atomic_write_text(root / "00-control" / "failures.jsonl", "")
    atomic_write_text(root / "00-control" / "INITIALIZATION_REPORT.md",
        "# Initialization Report\n\n"
        f"- Project: {project_name}\n- Project ID: {project_id}\n- Run ID: {run_id}\n"
        f"- Bootstrap Skill: {skill_version}\n- Runtime Template: {runtime_version}\n"
        f"- Created at: {created}\n- Status: skeleton and runtime initialized\n")

    # Copy project task templates for the planning phase, but not Bootstrap Skill source/tests/examples.
    task_templates = PROJECT_TEMPLATE / "task-templates"
    if task_templates.exists():
        dst = root / "00-control" / "task-templates"
        shutil.copytree(task_templates, dst, dirs_exist_ok=True)
    schemas = PROJECT_TEMPLATE / "schemas"
    if schemas.exists():
        shutil.copytree(schemas, root / "00-control" / "schemas", dirs_exist_ok=True)

    install_runtime(root)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--project-name", required=True)
    parser.add_argument("--project-type", default="general")
    parser.add_argument("--task-file", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    task_file = Path(args.task_file).expanduser().resolve()
    initialize(root, args.project_name, args.project_type, task_file)
    print("LOOP_SKELETON_AND_RUNTIME_READY")
    print(root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
