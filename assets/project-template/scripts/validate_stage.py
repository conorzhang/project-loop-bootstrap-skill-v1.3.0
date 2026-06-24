#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from atomic_state import read_json


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage-gate", type=Path, required=True)
    args = parser.parse_args()
    gate = read_json(args.stage_gate)
    required = set(gate.get("required_tasks", []))
    completed = set(gate.get("completed_tasks", []))
    missing = sorted(required - completed)
    if missing or gate.get("blocking_gaps"):
        print("stage gate failed")
        for item in missing:
            print(f"missing task: {item}")
        return 1
    print("stage gate ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
