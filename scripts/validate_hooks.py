from __future__ import annotations

import argparse
import json
from pathlib import Path


REQUIRED_EVENTS = {
    "SessionStart", "PreToolUse", "PostToolUse", "PreCompact",
    "PostCompact", "SubagentStop", "Stop"
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    path = root / ".codex" / "hooks.json"
    errors = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"HOOKS_INVALID\n- {exc}")
        return 1

    hooks = data.get("hooks", {})
    missing = REQUIRED_EVENTS - set(hooks)
    errors.extend(f"Missing event: {event}" for event in sorted(missing))

    stop_text = json.dumps(hooks.get("Stop", []), ensure_ascii=False)
    if '"decision": "block"' in stop_text:
        errors.append("Stop hook must not contain decision:block")
    if "stop_gate.py" not in stop_text:
        errors.append("Stop hook must call stop_gate.py")

    for event, groups in hooks.items():
        if not isinstance(groups, list):
            errors.append(f"{event} must be a list")
            continue
        for group in groups:
            handlers = group.get("hooks", [])
            if len(handlers) != 1:
                errors.append(f"{event} must have exactly one command handler per matcher group")
            for handler in handlers:
                if handler.get("type") != "command":
                    errors.append(f"{event} contains unsupported hook type")
                if handler.get("async") is True:
                    errors.append(f"{event} uses unsupported async hook")

    if errors:
        print("HOOKS_INVALID")
        for error in errors:
            print(f"- {error}")
        return 1
    print("HOOKS_VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
