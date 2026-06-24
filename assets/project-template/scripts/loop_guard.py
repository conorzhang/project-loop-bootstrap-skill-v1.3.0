#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path
from atomic_state import read_json, validate_state

def guard_mode(state):
    if state.get('goal_status')=='completed' or state.get('operational_state')=='completed': return 'read_only'
    if state.get('goal_status') in {'blocked','budget_exhausted'} or state.get('operational_state') in {'pause_pending','paused','resume_pending','blocked'}: return 'control_only'
    return 'work'

def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument('--project-root',default='.'); p.add_argument('--preflight',action='store_true'); a=p.parse_args()
    root=Path(a.project_root).resolve(); state=read_json(root/'00-control'/'STATE.json'); errors=validate_state(state)
    if errors:
        print('GUARD_INVALID_STATE'); [print(f'- {e}') for e in errors]; return 2
    mode=guard_mode(state); print(f'GUARD_MODE={mode}')
    if mode=='control_only':
        print('Business operations are paused. Control-plane commands remain available through scripts/loopctl.py.')
    return 0
if __name__=='__main__': raise SystemExit(main())
