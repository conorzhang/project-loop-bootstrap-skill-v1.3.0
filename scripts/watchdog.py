#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, signal, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from atomic_state import atomic_write_json, read_json, validate_state
from loop_control import fingerprint_diagnostics, request_pause

def now(): return datetime.now(timezone.utc)
def iso(): return now().replace(microsecond=0).isoformat()
def parse_time(v):
    try:return datetime.fromisoformat(v) if v else None
    except Exception:return None

def diagnostic(code,action,message): return {'code':code,'action':action,'message':message}

def check_once(root: Path) -> list[dict[str,Any]]:
    c=root/'00-control'; cfg=read_json(c/'WATCHDOG.json')
    if not cfg.get('enabled',True): return []
    try: state=read_json(c/'STATE.json')
    except Exception as e: return [diagnostic('invalid_state','pause',f'STATE.json unreadable: {e}')]
    errs=validate_state(state)
    if errs:return [diagnostic('invalid_state',cfg['rules']['invalid_state']['action'],'; '.join(errs))]
    if state.get('operational_state') in {'pause_pending','paused','blocked','completed'}: return []
    hb=read_json(c/'HEARTBEAT.json'); rules=cfg.get('rules',{}); out=[]; current=now()
    alive=parse_time(hb.get('last_alive_at')); progress=parse_time(hb.get('last_progress_at'))
    r=rules.get('stale_alive',{})
    if alive and (current-alive).total_seconds()>r.get('threshold_seconds',1800): out.append(diagnostic('stale_alive',r.get('action','warn'),'heartbeat is stale'))
    r=rules.get('stale_progress',{})
    if progress and (current-progress).total_seconds()>r.get('threshold_seconds',7200): out.append(diagnostic('stale_progress',r.get('action','warn'),'progress heartbeat is stale'))
    r=rules.get('no_progress_count',{})
    if state.get('no_progress_count',0)>=r.get('threshold',3): out.append(diagnostic('no_progress_count',r.get('action','pause'),'no-progress threshold reached'))
    r=rules.get('repeated_failures',{})
    if state.get('consecutive_failures',0)>=r.get('threshold',3): out.append(diagnostic('repeated_failures',r.get('action','pause'),'repeated-failure threshold reached'))
    r=rules.get('log_size',{})
    for name in ['events.jsonl','failures.jsonl']:
        p=c/name
        if p.exists() and p.stat().st_size>r.get('threshold_mb',512)*1024*1024: out.append(diagnostic('log_size',r.get('action','warn'),f'{name} exceeds threshold'))
    r=rules.get('stale_lock',{}); locks=c/'locks'
    if locks.exists():
        for p in locks.iterdir():
            if p.is_file() and current.timestamp()-p.stat().st_mtime>r.get('threshold_seconds',3600): out.append(diagnostic('stale_lock',r.get('action','pause'),f'stale lock: {p.name}'))
    return out

def update_status(root: Path, diagnostics):
    p=root/'00-control'/'WATCHDOG_STATUS.json'; old=read_json(p) if p.exists() else {'schema_version':1}
    fp=fingerprint_diagnostics(diagnostics); status='pause_requested' if any(d['action']=='pause' for d in diagnostics) else ('warning' if diagnostics else 'ok')
    data={'schema_version':1,'checked_at':iso(),'status':status,'diagnostics':diagnostics,'last_event_fingerprint':fp}
    atomic_write_json(p,data); return old.get('last_event_fingerprint')!=fp

def apply(root: Path, diagnostics):
    changed=update_status(root,diagnostics)
    pauses=[d for d in diagnostics if d['action']=='pause']
    if pauses:
        reason='; '.join(f"{d['code']}: {d['message']}" for d in pauses)
        request_pause(root,reason,'watchdog')
    if changed and diagnostics:
        with (root/'00-control'/'events.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps({'timestamp':iso(),'event':'watchdog_diagnostics','diagnostics':diagnostics},ensure_ascii=False)+'\n')

def maybe_terminate(root,cfg):
    if not cfg.get('terminate_process',False):return
    p=root/cfg.get('pid_file','00-control/CODEX.pid')
    try: os.kill(int(p.read_text().strip()),signal.SIGTERM)
    except Exception: pass

def inspect_project(project_root: Path):
    root=project_root.expanduser().resolve(); d=check_once(root); return {'checked_at':iso(),'project_root':str(root),'requested_stop':any(x['action'] in {'pause','halt'} for x in d),'diagnostics':d,'pid':os.getpid()}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--project-root',required=True); p.add_argument('--once',action='store_true'); a=p.parse_args(); root=Path(a.project_root).expanduser().resolve(); cfg=read_json(root/'00-control'/'WATCHDOG.json'); poll=int(cfg.get('poll_seconds',30))
    while True:
        d=check_once(root); apply(root,d)
        if d:
            print('WATCHDOG_DIAGNOSTICS'); [print(f"- {x['action']} {x['code']}: {x['message']}") for x in d]
        else: print('WATCHDOG_OK')
        if any(x['action'] in {'pause','halt'} for x in d): maybe_terminate(root,cfg); return 2
        if a.once:return 0
        time.sleep(poll)
if __name__=='__main__': raise SystemExit(main())
