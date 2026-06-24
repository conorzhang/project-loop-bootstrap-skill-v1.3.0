from __future__ import annotations
import argparse, subprocess, sys
from pathlib import Path
from common import load_json
from validate_project import validate

def infer_position(root: Path):
    state=load_json(root/'00-control'/'STATE.json'); queue=load_json(root/'00-control'/'QUEUE.json'); op=state.get('operational_state'); tid=state.get('current_task_id')
    if state.get('schema_version')==1 or 'pause_requested' in state:return 'legacy','Migrate Runtime before recovery'
    if state.get('goal_status')=='completed':return 'completed','No resume action'
    if op in {'pause_pending','paused'}:return 'paused','Run loopctl diagnose/resume, then /goal resume'
    if op=='blocked' or state.get('goal_status') in {'blocked','budget_exhausted'}:return 'blocked','Resolve blocker and resume with --clear-blocker'
    if tid is None:return 'not_started','Select first ready task'
    task=next((t for t in queue.get('tasks',[]) if t.get('task_id')==tid),None)
    if not task:return 'inconsistent','current_task_id missing from QUEUE'
    outputs=[root/p for p in task.get('output_files',[])]; exists=bool(outputs) and all(p.exists() and p.is_file() and p.stat().st_size>0 for p in outputs); phase=state.get('current_phase')
    if phase=='execute' and not exists:return 'executing','Continue current task execution'
    if exists and phase in {'execute','verify'}:return 'awaiting_verification','Run deterministic verification'
    return {'review':'awaiting_review','repair':'awaiting_repair','checkpoint':'awaiting_checkpoint','update_state':'awaiting_state_update'}.get(phase,'executing'),f'Continue from phase: {phase}'

def main():
 p=argparse.ArgumentParser(); p.add_argument('--project-root',required=True); a=p.parse_args(); root=Path(a.project_root).expanduser().resolve(); errors=validate(root)
 if errors:
  print('RECOVERY_BLOCKED'); [print(f'- {e}') for e in errors]; return 1
 pos,action=infer_position(root); st=load_json(root/'00-control'/'STATE.json'); report=f"# Recovery Report\n\n- Position: {pos}\n- Goal status: {st.get('goal_status')}\n- Operational state: {st.get('operational_state')}\n- Current stage: {st.get('current_stage')}\n- Current task: {st.get('current_task_id')}\n- Next action: {action}\n"; (root/'00-control'/'RECOVERY_REPORT.md').write_text(report,encoding='utf-8')
 if pos in {'blocked','inconsistent','legacy'}: print('RECOVERY_BLOCKED'); print(report); return 1
 if pos=='completed':print('PROJECT_ALREADY_COMPLETED');return 0
 print('RECOVERY_READY');print(report);return 0
if __name__=='__main__':raise SystemExit(main())
