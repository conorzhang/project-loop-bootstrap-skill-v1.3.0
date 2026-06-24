#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
from atomic_state import read_json, validate_state, validate_queue
from loop_control import diagnose

def infer(root):
    d=diagnose(root)
    if not d['ok']: return 'inconsistent','Run loopctl diagnose and repair/migrate control state'
    st=read_json(root/'00-control'/'STATE.json'); q=read_json(root/'00-control'/'QUEUE.json'); op=st.get('operational_state')
    if st.get('goal_status')=='completed':return 'completed','No resume action'
    if op in {'pause_pending','paused'}:return 'paused','Run loopctl resume, then /goal resume'
    if op=='blocked':return 'blocked','Resolve blocker, then loopctl resume --clear-blocker'
    tid=st.get('current_task_id')
    if not tid:return 'not_started','Select first ready task'
    task=next((t for t in q.get('tasks',[]) if t.get('task_id')==tid),None)
    outputs=[root/p for p in task.get('output_files',[])] if task else []
    exists=bool(outputs) and all(p.exists() and p.is_file() and p.stat().st_size>0 for p in outputs)
    phase=st.get('current_phase')
    if phase=='execute' and not exists:return 'executing','Continue current task'
    if exists and phase in {'execute','verify'}:return 'awaiting_verification','Run deterministic verification'
    return {'review':'awaiting_review','repair':'awaiting_repair','checkpoint':'awaiting_checkpoint','update_state':'awaiting_state_update'}.get(phase,'executing'),f'Continue from phase {phase}'

def main():
    p=argparse.ArgumentParser(); p.add_argument('--project-root',default='.'); a=p.parse_args(); root=Path(a.project_root).resolve(); pos,action=infer(root); st=read_json(root/'00-control'/'STATE.json')
    report=f"# Recovery Report\n\n- Position: {pos}\n- Goal status: {st.get('goal_status')}\n- Operational state: {st.get('operational_state')}\n- Current stage: {st.get('current_stage')}\n- Current task: {st.get('current_task_id')}\n- Next action: {action}\n"
    (root/'00-control'/'RECOVERY_REPORT.md').write_text(report,encoding='utf-8')
    print('RECOVERY_BLOCKED' if pos in {'blocked','inconsistent'} else ('PROJECT_ALREADY_COMPLETED' if pos=='completed' else 'RECOVERY_READY')); print(report); return 1 if pos in {'blocked','inconsistent'} else 0
if __name__=='__main__': raise SystemExit(main())
