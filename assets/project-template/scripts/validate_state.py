#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path
from atomic_state import read_json, validate_state

def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument('--state',type=Path,default=Path('00-control/STATE.json')); a=p.parse_args()
    errors=validate_state(read_json(a.state))
    if errors:
        for e in errors: print(e)
        return 1
    print('STATE_OK'); return 0
if __name__=='__main__': raise SystemExit(main())
