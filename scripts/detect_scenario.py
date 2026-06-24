from __future__ import annotations
import argparse
from pathlib import Path
from common import load_json, ProjectError

def detect(root: Path) -> str:
    if not root.exists(): return 'MISSING_DIRECTORY'
    if not root.is_dir(): return 'INVALID_LOOP_PROJECT'
    entries=[p for p in root.iterdir() if p.name!='.DS_Store']
    if not entries:return 'EMPTY_DIRECTORY'
    c=root/'00-control'; m=c/'PROJECT_MANIFEST.json'; s=c/'STATE.json'; q=c/'QUEUE.json'
    if not m.exists():return 'NON_LOOP_DIRECTORY'
    try: manifest=load_json(m); state=load_json(s); load_json(q)
    except ProjectError:return 'INVALID_LOOP_PROJECT'
    if manifest.get('loop_driver')!='goal':return 'INVALID_LOOP_PROJECT'
    if state.get('schema_version')==1 or 'pause_requested' in state or (c/'PAUSE_REQUESTED').exists() or (root/'PAUSE_REQUESTED').exists(): return 'LEGACY_LOOP_PROJECT'
    if state.get('goal_status')=='completed':return 'COMPLETED_LOOP_PROJECT'
    if state.get('operational_state') in {'pause_pending','paused'}:return 'PAUSED_LOOP_PROJECT'
    if state.get('goal_status') in {'blocked','budget_exhausted'} or state.get('operational_state')=='blocked':return 'BLOCKED_LOOP_PROJECT'
    if state.get('goal_status') in {'ready','active','final_audit'}:return 'ACTIVE_LOOP_PROJECT'
    if state.get('goal_status')=='initializing':return 'NEW_LOOP_SKELETON'
    return 'INVALID_LOOP_PROJECT'

def main():
 p=argparse.ArgumentParser(); p.add_argument('--project-root',required=True); a=p.parse_args(); print(detect(Path(a.project_root).expanduser().resolve())); return 0
if __name__=='__main__':raise SystemExit(main())
