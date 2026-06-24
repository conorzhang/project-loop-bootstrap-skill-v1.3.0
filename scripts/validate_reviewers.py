from __future__ import annotations

import argparse
import re
from pathlib import Path


REVIEWERS = {
    "runtime-reviewer.toml": "runtime_reviewer",
    "evidence-reviewer.toml": "evidence_reviewer",
    "final-reviewer.toml": "final_reviewer",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    errors = []
    for filename, expected_name in REVIEWERS.items():
        path = root / ".codex" / "agents" / filename
        if not path.exists():
            errors.append(f"Missing reviewer: {filename}")
            continue
        text = path.read_text(encoding="utf-8")
        name_match = re.search(r'^name\s*=\s*"([^"]+)"', text, re.MULTILINE)
        if not name_match or name_match.group(1) != expected_name:
            errors.append(f"Reviewer name mismatch: {filename}")
        for required in ("description", "developer_instructions"):
            if not re.search(rf"^{required}\s*=", text, re.MULTILINE):
                errors.append(f"{filename} missing {required}")
        if "Do not modify business outputs" not in text and "Do not modify project deliverables" not in text:
            errors.append(f"{filename} lacks no-modification boundary")
    if errors:
        print("REVIEWERS_INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print("REVIEWERS_VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
