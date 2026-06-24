from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    filename = "GOAL_RESUME_COMMAND.txt" if args.resume else "GOAL_COMMAND.txt"
    path = root / "00-control" / filename
    if not path.exists():
        raise SystemExit(f"Missing command file: {path}")
    print(path.read_text(encoding="utf-8").strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
