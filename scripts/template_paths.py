from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
PROJECT_TEMPLATE = SKILL_ROOT / "assets" / "project-template"
CONTROL_TEMPLATES = PROJECT_TEMPLATE / "00-control"
COMMAND_TEMPLATES = PROJECT_TEMPLATE / "command-templates"
SCHEMAS = PROJECT_TEMPLATE / "schemas"
RUNTIME_SCRIPTS = PROJECT_TEMPLATE / "scripts"
RUNTIME_HOOKS = PROJECT_TEMPLATE / ".codex" / "hooks"
RUNTIME_AGENTS = PROJECT_TEMPLATE / ".codex" / "agents"
