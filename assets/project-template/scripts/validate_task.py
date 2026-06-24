#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from atomic_state import read_json


def can_complete_task(task: dict, review: dict | None = None, verification_passed: bool = False) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not verification_passed:
        errors.append("verification has not passed")
    if task.get("review_required", True):
        if not review:
            errors.append("review is required")
        elif review.get("result") != "pass":
            errors.append("review did not pass")
        elif review.get("blocking_findings"):
            errors.append("review has blocking findings")
    if task.get("evidence_required") and not task.get("output_files"):
        errors.append("evidence is required but no output_files are declared")
    return not errors, errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", type=Path, required=True)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--verification-passed", action="store_true")
    args = parser.parse_args()
    review = read_json(args.review) if args.review else None
    ok, errors = can_complete_task(read_json(args.task), review, args.verification_passed)
    if not ok:
        for error in errors:
            print(error)
        return 1
    print("task completion gate ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
