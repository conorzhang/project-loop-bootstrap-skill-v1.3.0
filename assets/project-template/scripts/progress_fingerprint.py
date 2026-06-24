#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from atomic_state import content_fingerprint


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    print(content_fingerprint(args.paths))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
