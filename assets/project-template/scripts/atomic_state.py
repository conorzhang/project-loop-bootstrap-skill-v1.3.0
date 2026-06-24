#!/usr/bin/env python3
"""Shared manifest, state, queue, and atomic JSON helpers for Runtime schema v2."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GOAL_STATUSES = {"initializing","ready","active","blocked","budget_exhausted","final_audit","completed"}
OPERATIONAL_STATES = {"initializing","running","pause_pending","paused","resume_pending","blocked","final_audit","completed"}
PHASES = {"precheck","select","execute","verify","review","repair","checkpoint","update_state","final_audit","stopped"}
TASK_STATUSES = {"pending","ready","in_progress","verification_failed","review_failed","blocked","completed","skipped"}
STATUS_TRANSITIONS = {
    "initializing": {"ready", "blocked"},
    "ready": {"active", "blocked"},
    "active": {"active", "blocked", "budget_exhausted", "final_audit"},
    "blocked": {"ready", "active", "blocked"},
    "budget_exhausted": {"blocked", "active"},
    "final_audit": {"completed", "blocked", "active"},
    "completed": set(),
}
OPERATIONAL_TRANSITIONS = {
    "initializing": {"running", "blocked"},
    "running": {"pause_pending", "blocked", "final_audit", "completed"},
    "pause_pending": {"paused", "resume_pending", "blocked"},
    "paused": {"resume_pending", "blocked"},
    "resume_pending": {"running", "blocked"},
    "blocked": {"resume_pending", "blocked"},
    "final_audit": {"running", "blocked", "completed"},
    "completed": set(),
}
PHASE_TRANSITIONS = {
    "precheck": {"select", "stopped"}, "select": {"execute", "stopped"},
    "execute": {"verify", "stopped"}, "verify": {"review", "repair", "checkpoint", "stopped"},
    "review": {"repair", "checkpoint", "stopped"}, "repair": {"verify", "stopped"},
    "checkpoint": {"update_state", "stopped"}, "update_state": {"precheck", "final_audit", "stopped"},
    "final_audit": {"stopped"}, "stopped": {"precheck"},
}

class ValidationError(ValueError): pass

def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def read_json(path: Path) -> Any:
    with path.open('r', encoding='utf-8') as f: return json.load(f)

def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f'.{path.name}.', suffix='.tmp', dir=path.parent)
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp_path, path)
        try: dir_fd = os.open(path.parent, os.O_DIRECTORY)
        except (AttributeError, OSError): return
        try: os.fsync(dir_fd)
        finally: os.close(dir_fd)
    finally:
        if tmp_path.exists(): tmp_path.unlink()

def project_root_from_manifest(path: Path) -> Path:
    manifest = read_json(path); root = manifest.get('project_root')
    if not root: raise ValidationError('manifest.project_root is required')
    return Path(root).resolve()

def control_path(project_root: Path, manifest: dict[str, Any], key: str) -> Path:
    value = manifest.get(key)
    if not value: raise ValidationError(f'manifest.{key} is required')
    return (project_root / value).resolve()

def load_project(project_root: Path):
    manifest = read_json(project_root/'00-control'/'PROJECT_MANIFEST.json')
    root = Path(manifest['project_root']).resolve()
    if root != project_root.resolve(): raise ValidationError(f'manifest.project_root mismatch: {root} != {project_root.resolve()}')
    state = read_json(control_path(project_root, manifest, 'state_file'))
    queue = read_json(control_path(project_root, manifest, 'queue_file'))
    return manifest, state, queue

def validate_manifest(manifest: dict[str, Any]) -> list[str]:
    errors=[]
    required=['schema_version','project_id','project_name','project_type','template_version','project_root','created_at','updated_at','goal_file','task_brief_file','state_file','queue_file','coverage_file','output_directory','loop_driver','status']
    for key in required:
        if key not in manifest: errors.append(f'missing manifest key: {key}')
    if manifest.get('loop_driver') != 'goal': errors.append('manifest.loop_driver must be goal')
    if manifest.get('schema_version') != 1: errors.append('manifest.schema_version must be 1')
    if manifest.get('runtime_schema_version', 1) != 2: errors.append('manifest.runtime_schema_version must be 2')
    return errors

def is_legacy_state(state: dict[str, Any]) -> bool:
    return state.get('schema_version') == 1 or 'pause_requested' in state

def validate_state(state: dict[str, Any]) -> list[str]:
    errors=[]
    if is_legacy_state(state):
        return ['legacy state schema detected; run: python3 scripts/loopctl.py migrate-legacy']
    required=['schema_version','project_id','run_id','goal_status','operational_state','state_version','control_epoch','current_stage','current_task_id','current_phase','iteration','stage_iteration','task_attempt','repair_attempt','consecutive_failures','no_progress_count','pause','blocker','updated_at']
    for key in required:
        if key not in state: errors.append(f'missing state key: {key}')
    if state.get('schema_version') != 2: errors.append('state.schema_version must be 2')
    if state.get('goal_status') not in GOAL_STATUSES: errors.append(f"invalid goal_status: {state.get('goal_status')}")
    if state.get('operational_state') not in OPERATIONAL_STATES: errors.append(f"invalid operational_state: {state.get('operational_state')}")
    if state.get('current_phase') not in PHASES: errors.append(f"invalid current_phase: {state.get('current_phase')}")
    if state.get('goal_status') == 'completed' and state.get('current_task_id') is not None: errors.append('completed project must not have current_task_id')
    if state.get('operational_state') == 'completed' and state.get('goal_status') != 'completed': errors.append('operational_state=completed requires goal_status=completed')
    pause = state.get('pause')
    if not isinstance(pause, dict): errors.append('pause must be an object')
    blocker = state.get('blocker')
    if not isinstance(blocker, dict): errors.append('blocker must be an object')
    return errors

def validate_queue(queue: dict[str, Any]) -> list[str]:
    errors=[]; tasks=queue.get('tasks')
    if not isinstance(tasks, list): return ['queue.tasks must be a list']
    seen=set()
    for i,task in enumerate(tasks):
        prefix=f'tasks[{i}]'
        for key in ['task_id','stage_id','task_type','title','priority','depends_on','status','attempts','max_attempts','input_files','output_files','acceptance_criteria','verification_commands','review_required','evidence_required','allowed_write_paths','blocker']:
            if key not in task: errors.append(f'{prefix} missing key: {key}')
        task_id=task.get('task_id')
        if task_id in seen: errors.append(f'duplicate task_id: {task_id}')
        seen.add(task_id)
        if task.get('status') not in TASK_STATUSES: errors.append(f"{prefix} invalid status: {task.get('status')}")
    return errors

def assert_status_transition(old: str, new: str) -> None:
    if new not in STATUS_TRANSITIONS.get(old,set()): raise ValidationError(f'illegal goal_status transition: {old} -> {new}')

def assert_operational_transition(old: str, new: str) -> None:
    if new not in OPERATIONAL_TRANSITIONS.get(old,set()): raise ValidationError(f'illegal operational_state transition: {old} -> {new}')

def assert_phase_transition(old: str, new: str) -> None:
    if new not in PHASE_TRANSITIONS.get(old,set()): raise ValidationError(f'illegal current_phase transition: {old} -> {new}')

def content_fingerprint(paths: list[Path]) -> str:
    h=hashlib.sha256()
    for path in sorted(paths):
        if not path.exists() or not path.is_file(): continue
        h.update(str(path).encode()); h.update(b'\0'); h.update(path.read_bytes()); h.update(b'\0')
    return h.hexdigest()

def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument('json_file', type=Path); a=p.parse_args()
    data=read_json(a.json_file); atomic_write_json(a.json_file,data); print(f'validated atomic rewrite: {a.json_file}'); return 0
if __name__=='__main__': raise SystemExit(main())
