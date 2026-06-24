#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from atomic_state import read_json, validate_manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=Path("00-control/PROJECT_MANIFEST.json"))
    args = parser.parse_args()
    errors = validate_manifest(read_json(args.manifest))
    if errors:
        for error in errors:
            print(error)
        return 1
    print("manifest ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
