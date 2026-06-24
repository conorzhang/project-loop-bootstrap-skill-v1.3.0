#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, os, uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from contextlib import contextmanager
import time
from atomic_state import atomic_write_json, read_json, validate_state, validate_queue

def now() -> str: return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as f:
        f.write(json.dumps(record, ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())


@contextmanager
def control_lock(root: Path, timeout_seconds: float = 10.0):
    lock = root / '00-control' / 'locks' / 'control.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.time() + timeout_seconds
    fd = None
    while fd is None:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"pid={os.getpid()} time={now()}\n".encode())
            os.fsync(fd)
        except FileExistsError:
            if time.time() >= deadline:
                raise TimeoutError(f'control lock busy: {lock}')
            time.sleep(0.05)
    try:
        yield
    finally:
        try:
            if fd is not None: os.close(fd)
        finally:
            lock.unlink(missing_ok=True)

def paths(root: Path):
    c=root/'00-control'; return c, c/'STATE.json', c/'QUEUE.json', c/'events.jsonl'

def event(root: Path, name: str, state: dict[str, Any], details: dict[str, Any] | None=None) -> None:
    c,_,_,events=paths(root)
    append_jsonl(events, {'timestamp':now(),'event':name,'state_version':state.get('state_version'),'control_epoch':state.get('control_epoch'),'current_task_id':state.get('current_task_id'),'details':details or {}})

def mutate(root: Path, mutator, event_name: str, details: dict[str, Any] | None=None) -> dict[str, Any]:
    root=root.resolve(); c,state_path,_,_=paths(root)
    with control_lock(root):
        state=read_json(state_path)
        state=mutator(state)
        state['state_version']=int(state.get('state_version',0))+1
        state['control_epoch']=int(state.get('control_epoch',0))+1
        state['updated_at']=now()
        errors=validate_state(state)
        if errors: raise ValueError('; '.join(errors))
        atomic_write_json(state_path,state); event(root,event_name,state,details); return state

def request_pause(root: Path, reason: str, source: str='operator') -> dict[str, Any]:
    def f(s):
        if s.get('goal_status')=='completed': raise ValueError('completed project cannot be paused')
        if s.get('operational_state') in {'pause_pending','paused'}: return s
        s['operational_state']='pause_pending'
        s['pause']={'request_id':f'pause-{uuid.uuid4().hex[:12]}','requested_at':now(),'requested_by':source,'reason':reason,'acknowledged_at':None,'resume_required':True,'previous_next_action':s.get('next_action')}
        s['next_action']='Pause Codex goal, then use loopctl diagnose/resume when ready'
        return s
    return mutate(root,f,'pause_requested',{'reason':reason,'source':source})

def acknowledge_pause(root: Path) -> dict[str, Any]:
    def f(s):
        if s.get('operational_state') not in {'pause_pending','paused'}: raise ValueError('no pending pause')
        s['operational_state']='paused'; p=dict(s.get('pause') or {}); p['acknowledged_at']=now(); p['resume_required']=True; s['pause']=p
        s['next_action']='Run loopctl diagnose, then loopctl resume, then /goal resume'
        return s
    return mutate(root,f,'pause_acknowledged')

def resume(root: Path, reason: str, clear_blocker: bool=False, reset_transient: bool=False) -> dict[str, Any]:
    root=root.resolve(); _,state_path,queue_path,_=paths(root)
    st=read_json(state_path); q=read_json(queue_path)
    errors=validate_state(st)+validate_queue(q)
    if errors: raise ValueError('cannot resume invalid control state: '+'; '.join(errors))
    if st.get('goal_status')=='completed': raise ValueError('completed project cannot resume')
    if st.get('operational_state')=='blocked' and not clear_blocker: raise ValueError('blocked project requires --clear-blocker')
    def f(s):
        s['operational_state']='resume_pending'
        if clear_blocker:
            s['blocker']={'code':None,'reason':None,'created_at':None,'recoverable':True}
            if s.get('goal_status') in {'blocked','budget_exhausted'}: s['goal_status']='active'
        previous=(s.get('pause') or {}).get('previous_next_action')
        s['pause']={'request_id':None,'requested_at':None,'requested_by':None,'reason':None,'acknowledged_at':None,'resume_required':False,'previous_next_action':None}
        if reset_transient:
            s['no_progress_count']=0; s['consecutive_failures']=0; s['last_failure_signature']=None
        s['operational_state']='running'; s['next_action']=previous or 'Continue current task from persisted phase'
        return s
    state=mutate(root,f,'project_resumed',{'reason':reason,'clear_blocker':clear_blocker,'reset_transient':reset_transient})
    for marker in [root/'PAUSE_REQUESTED', root/'00-control'/'PAUSE_REQUESTED']:
        if marker.exists(): marker.unlink()
    return state

def block(root: Path, code: str, reason: str, recoverable: bool=True) -> dict[str, Any]:
    def f(s):
        if s.get('goal_status')!='completed': s['goal_status']='blocked'
        s['operational_state']='blocked'; s['blocker']={'code':code,'reason':reason,'created_at':now(),'recoverable':recoverable}; s['next_action']='Resolve blocker, run loopctl diagnose, then resume with --clear-blocker'; return s
    return mutate(root,f,'project_blocked',{'code':code,'reason':reason,'recoverable':recoverable})

def migrate_legacy(root: Path) -> dict[str, Any]:
    root=root.resolve(); _,state_path,_,_=paths(root); old=read_json(state_path)
    if old.get('schema_version')==2 and 'pause_requested' not in old:
        for marker in [root/'PAUSE_REQUESTED',root/'00-control'/'PAUSE_REQUESTED']:
            if marker.exists(): marker.unlink()
        return old
    paused=bool(old.get('pause_requested')) or any(p.exists() for p in [root/'PAUSE_REQUESTED',root/'00-control'/'PAUSE_REQUESTED'])
    old.pop('pause_requested',None); legacy_reason=old.pop('blocked_reason',None)
    old['schema_version']=2; old['state_version']=int(old.get('state_version',0)); old['control_epoch']=int(old.get('control_epoch',0))
    old['operational_state']='paused' if paused else ('blocked' if old.get('goal_status') in {'blocked','budget_exhausted'} else ('completed' if old.get('goal_status')=='completed' else 'running'))
    old['pause']={'request_id':f'legacy-{uuid.uuid4().hex[:8]}' if paused else None,'requested_at':now() if paused else None,'requested_by':'legacy-migration' if paused else None,'reason':'migrated legacy pause_requested' if paused else None,'acknowledged_at':now() if paused else None,'resume_required':paused,'previous_next_action':old.get('next_action') if paused else None}
    old['blocker']={'code':'legacy-blocker' if legacy_reason else None,'reason':legacy_reason,'created_at':now() if legacy_reason else None,'recoverable':True}
    old['updated_at']=now(); old['state_version']+=1; old['control_epoch']+=1
    errors=validate_state(old)
    if errors: raise ValueError('; '.join(errors))
    atomic_write_json(state_path,old)
    for marker in [root/'PAUSE_REQUESTED',root/'00-control'/'PAUSE_REQUESTED']:
        if marker.exists(): marker.unlink()
    event(root,'legacy_pause_migrated',old,{'was_paused':paused})
    return old

def diagnose(root: Path) -> dict[str, Any]:
    root=root.resolve(); c,state_path,queue_path,_=paths(root); issues=[]
    try: state=read_json(state_path); issues.extend(validate_state(state))
    except Exception as e: state={}; issues.append(f'state read failed: {e}')
    try: queue=read_json(queue_path); issues.extend(validate_queue(queue))
    except Exception as e: queue={}; issues.append(f'queue read failed: {e}')
    legacy=[str(p) for p in [root/'PAUSE_REQUESTED',c/'PAUSE_REQUESTED'] if p.exists()]
    if legacy: issues.append('legacy PAUSE_REQUESTED marker exists; run migrate-legacy')
    task_id=state.get('current_task_id'); task=next((t for t in queue.get('tasks',[]) if t.get('task_id')==task_id),None) if task_id else None
    if task_id and not task: issues.append(f'current task missing from queue: {task_id}')
    return {'ok':not issues,'project_root':str(root),'goal_status':state.get('goal_status'),'operational_state':state.get('operational_state'),'current_stage':state.get('current_stage'),'current_task_id':task_id,'current_phase':state.get('current_phase'),'issues':issues,'next_action':state.get('next_action')}

def summary(root: Path) -> dict[str, Any]:
    d=diagnose(root); return d

def fingerprint_diagnostics(items: list[dict[str, Any]]) -> str:
    return hashlib.sha256(json.dumps(items,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
