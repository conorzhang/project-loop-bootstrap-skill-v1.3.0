#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import uuid
from pathlib import Path

from atomic_state import atomic_write_json, read_json, utc_now


TEMPLATE_ROOT = Path(__file__).resolve().parents[1]


def load_template(name: str) -> dict:
    return read_json(TEMPLATE_ROOT / "control-templates" / name)


def safe_project_root(path: Path) -> Path:
    root = path.resolve()
    if root == Path("/"):
        raise ValueError("refuse to initialize project at filesystem root")
    if (root / ".git").exists():
        raise ValueError("refuse to initialize directly inside an existing git root")
    root.mkdir(parents=True, exist_ok=True)
    if any(root.iterdir()):
        allowed = {"AGENTS.md"}
        unexpected = [p.name for p in root.iterdir() if p.name not in allowed]
        if unexpected:
            raise ValueError(f"target directory is not empty: {unexpected[:5]}")
    return root


def copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"))


def render_md(template_name: str, target: Path) -> None:
    source = TEMPLATE_ROOT / "control-templates" / template_name
    target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")


def empty_task_queue(project_id: str) -> dict:
    queue = load_template("QUEUE.template.json")
    queue["project_id"] = project_id
    return queue


def initialize(project_root: Path, project_name: str, project_type: str, task_file: Path) -> Path:
    root = safe_project_root(project_root)
    control = root / "00-control"
    control.mkdir(parents=True, exist_ok=True)
    (control / "locks").mkdir(exist_ok=True)
    for dirname in ["scripts", "shared", "output"]:
        (root / dirname).mkdir(exist_ok=True)

    copy_tree(TEMPLATE_ROOT / "scripts", root / "scripts")
    copy_tree(TEMPLATE_ROOT / ".codex", root / ".codex")
    hooks_template = root / ".codex" / "hooks.template.json"
    if hooks_template.exists():
        hooks_template.replace(root / ".codex" / "hooks.json")
    (root / "AGENTS.md").write_text(
        (TEMPLATE_ROOT / "AGENTS.template.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    now = utc_now()
    project_id = str(uuid.uuid4())
    run_id = str(uuid.uuid4())
    manifest = load_template("PROJECT_MANIFEST.template.json")
    manifest.update(
        {
            "project_id": project_id,
            "project_name": project_name,
            "project_type": project_type,
            "project_root": str(root),
            "created_at": now,
            "updated_at": now,
            "status": "ready",
        }
    )
    state = load_template("STATE.template.json")
    state.update(
        {
            "project_id": project_id,
            "run_id": run_id,
            "goal_status": "ready",
            "current_phase": "precheck",
            "updated_at": now,
            "next_action": "run pre-flight audit, then start /goal",
        }
    )
    heartbeat = load_template("HEARTBEAT.template.json")
    heartbeat.update(
        {
            "project_id": project_id,
            "run_id": run_id,
            "session_id": "",
            "last_alive_at": now,
            "last_progress_at": now,
            "expected_next_action": "pre-flight audit",
        }
    )
    coverage = load_template("COVERAGE.template.json")
    coverage["project_id"] = project_id

    atomic_write_json(control / "PROJECT_MANIFEST.json", manifest)
    atomic_write_json(control / "STATE.json", state)
    atomic_write_json(control / "QUEUE.json", empty_task_queue(project_id))
    atomic_write_json(control / "BUDGET.json", load_template("BUDGET.template.json"))
    atomic_write_json(control / "HEARTBEAT.json", heartbeat)
    atomic_write_json(control / "COVERAGE.json", coverage)
    render_md("GOAL.template.md", control / "GOAL.md")
    render_md("LOOP_PROTOCOL.md", control / "LOOP_PROTOCOL.md")
    render_md("CHECKPOINT.template.md", control / "CHECKPOINT.md")
    render_md("BLOCKER.template.md", control / "BLOCKER.md")
    render_md("QUALITY_GATES.template.md", control / "QUALITY_GATES.md")
    render_md("REVIEW_POLICY.template.md", control / "REVIEW_POLICY.md")
    render_md("SOURCE_POLICY.template.md", control / "SOURCE_POLICY.md")
    render_md("FINAL_ACCEPTANCE.template.md", control / "FINAL_ACCEPTANCE.md")
    (control / "task-brief.md").write_text(task_file.read_text(encoding="utf-8"), encoding="utf-8")
    (control / "events.jsonl").write_text("", encoding="utf-8")
    (control / "failures.jsonl").write_text("", encoding="utf-8")
    report = control / "PRE_FLIGHT_REPORT.md"
    report.write_text(
        "\n".join(
            [
                "# Pre-flight Report",
                "",
                f"- initialized_at: {now}",
                f"- project_id: {project_id}",
                f"- run_id: {run_id}",
                "- task_queue: empty, generate project-specific atomic tasks before /goal",
                "- started_goal: false",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--project-name", required=True)
    parser.add_argument("--project-type", required=True)
    parser.add_argument("--task-file", type=Path, required=True)
    args = parser.parse_args()
    report = initialize(args.project_root, args.project_name, args.project_type, args.task_file)
    print(f"initialized: {report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
