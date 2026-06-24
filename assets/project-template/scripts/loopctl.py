#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
from loop_control import acknowledge_pause, block, diagnose, migrate_legacy, request_pause, resume, summary

def main() -> int:
    p=argparse.ArgumentParser(description='Control-plane CLI for Agent Loop Runtime')
    p.add_argument('--project-root', default='.')
    sub=p.add_subparsers(dest='command', required=True)
    sub.add_parser('status'); sub.add_parser('diagnose'); sub.add_parser('validate'); sub.add_parser('acknowledge-pause'); sub.add_parser('migrate-legacy')
    x=sub.add_parser('pause'); x.add_argument('--reason', required=True); x.add_argument('--source', default='operator')
    x=sub.add_parser('resume'); x.add_argument('--reason', required=True); x.add_argument('--clear-blocker', action='store_true'); x.add_argument('--reset-transient', action='store_true')
    x=sub.add_parser('block'); x.add_argument('--code', required=True); x.add_argument('--reason', required=True); x.add_argument('--non-recoverable', action='store_true')
    a=p.parse_args(); root=Path(a.project_root).expanduser().resolve()
    try:
        if a.command=='status': result=summary(root)
        elif a.command in {'diagnose','validate'}:
            result=diagnose(root)
            print(json.dumps(result,ensure_ascii=False,indent=2)); return 0 if result['ok'] else 1
        elif a.command=='pause': result=request_pause(root,a.reason,a.source)
        elif a.command=='acknowledge-pause': result=acknowledge_pause(root)
        elif a.command=='resume': result=resume(root,a.reason,a.clear_blocker,a.reset_transient)
        elif a.command=='block': result=block(root,a.code,a.reason,not a.non_recoverable)
        elif a.command=='migrate-legacy': result=migrate_legacy(root)
        else: raise ValueError('unsupported command')
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
    except Exception as e:
        print(f'LOOPCTL_ERROR: {e}'); return 2
if __name__=='__main__': raise SystemExit(main())
