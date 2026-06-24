#!/usr/bin/env python3
"""Deprecated compatibility wrapper. Use loopctl resume instead."""
from __future__ import annotations
import argparse
from pathlib import Path
from loop_control import resume

def main():
 p=argparse.ArgumentParser();p.add_argument('--project-root',type=Path,default=Path.cwd());p.add_argument('--reason',default='compatibility reset');p.add_argument('--clear-blocker',action='store_true');a=p.parse_args();resume(a.project_root.resolve(),a.reason,a.clear_blocker,True);print('RUNTIME_RESUMED');return 0
if __name__=='__main__':raise SystemExit(main())
