from __future__ import annotations

import argparse
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def run(command: list[str]) -> tuple[int, str]:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=20)
        return result.returncode, (result.stdout + result.stderr).strip()
    except Exception as exc:
        return 1, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    root = Path(args.project_root).expanduser().resolve()
    codex = shutil.which("codex")
    lines = [
        "# Capability Report",
        "",
        f"- Generated at: {datetime.now(timezone.utc).isoformat()}",
        f"- Project root: `{root}`",
        f"- Python: `{shutil.which('python3') or 'not found'}`",
        f"- Git: `{shutil.which('git') or 'not found'}`",
        f"- Codex: `{codex or 'not found'}`",
    ]
    if codex:
        code, output = run([codex, "--version"])
        lines.append(f"- Codex version command exit: `{code}`")
        lines.append("")
        lines.append("```text")
        lines.append(output[:4000])
        lines.append("```")
    lines.extend([
        "",
        "## Required runtime checks",
        "",
        "- Hooks are project-scoped under `.codex/hooks.json` and require project trust.",
        "- New or changed command hooks must be reviewed with `/hooks` before they run.",
        "- `/goal` must be available; if absent, enable the official goals feature in the current Codex installation.",
        "- Project-scoped custom reviewers are installed under `.codex/agents/`.",
        "- The Skill does not automatically trust hooks or start `/goal`.",
    ])
    path = root / "00-control" / "CAPABILITY_REPORT.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
