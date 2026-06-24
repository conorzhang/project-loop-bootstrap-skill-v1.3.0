from __future__ import annotations

import argparse
import json
from pathlib import Path


HOOK_FILES = [
    "_common.py", "session_start.py", "pre_tool_use.py", "post_tool_use.py",
    "pre_compact.py", "post_compact.py", "subagent_stop.py", "stop_gate.py"
]
AGENT_FILES = [
    "runtime-reviewer.toml", "evidence-reviewer.toml", "final-reviewer.toml"
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    errors = []

    hooks_path = root / ".codex" / "hooks.json"
    if not hooks_path.exists():
        errors.append("Missing .codex/hooks.json")
    else:
        try:
            hooks = json.loads(hooks_path.read_text(encoding="utf-8"))
            stop = hooks.get("hooks", {}).get("Stop", [])
            text = json.dumps(stop)
            if '"decision": "block"' in text:
                errors.append("Stop hook config contains continuation decision")
        except Exception as exc:
            errors.append(f"Invalid hooks.json: {exc}")

    for name in HOOK_FILES:
        if not (root / ".codex" / "hooks" / name).exists():
            errors.append(f"Missing hook: {name}")
    for name in AGENT_FILES:
        if not (root / ".codex" / "agents" / name).exists():
            errors.append(f"Missing reviewer: {name}")

    for rel in [
        "00-control/WATCHDOG.json",
        "00-control/GOAL_COMMAND.txt",
        "00-control/GOAL_RESUME_COMMAND.txt",
        "00-control/WATCHDOG_COMMAND.txt",
        "scripts/watchdog.py",
        "scripts/loopctl.py",
        "scripts/loop_control.py",
        "00-control/CONTROL_POLICY.md",
        "00-control/WATCHDOG_STATUS.json",
        "scripts/review_gate.py",
        "scripts/final_gate.py",
    ]:
        if not (root / rel).exists():
            errors.append(f"Missing runtime file: {rel}")

    if errors:
        print("RUNTIME_INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print("RUNTIME_VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
