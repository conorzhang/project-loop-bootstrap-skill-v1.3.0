#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from atomic_state import read_json, validate_queue


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, default=Path("00-control/QUEUE.json"))
    args = parser.parse_args()
    errors = validate_queue(read_json(args.queue))
    if errors:
        for error in errors:
            print(error)
        return 1
    print("queue ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
