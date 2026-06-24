#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from atomic_state import read_json


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--coverage", type=Path, default=Path("00-control/COVERAGE.json"))
    args = parser.parse_args()
    coverage = read_json(args.coverage)
    missing_outputs = set(coverage.get("required_outputs", [])) - set(coverage.get("completed_outputs", []))
    missing_criteria = set(coverage.get("required_acceptance_criteria", [])) - set(
        coverage.get("satisfied_acceptance_criteria", [])
    )
    gaps = list(coverage.get("open_gaps", []))
    if missing_outputs or missing_criteria or gaps:
        for item in sorted(missing_outputs):
            print(f"missing output: {item}")
        for item in sorted(missing_criteria):
            print(f"missing acceptance criterion: {item}")
        for item in gaps:
            print(f"open gap: {item}")
        return 1
    print("coverage ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
