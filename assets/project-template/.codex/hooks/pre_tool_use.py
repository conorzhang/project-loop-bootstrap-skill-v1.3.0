from pathlib import Path
from _common import *

data=read_stdin_json(); tool_name=data.get('tool_name',''); tool_input=data.get('tool_input') or {}; command=tool_input.get('command','') if isinstance(tool_input,dict) else ''
st=state(); mode=guard_mode(st); task=current_task(); write_tool=tool_name in {'Bash','apply_patch','Edit','Write'}

if tool_name=='Bash':
    reason=dangerous_shell_reason(command)
    if reason: emit_json(deny(reason)); raise SystemExit(0)

if mode in {'control_only','read_only'}:
    if tool_name=='Bash' and is_safe_control_command(command):
        update_alive(data,f'PreToolUse:control:{command[:80]}')
        emit_json(allow_context(f'Guard mode={mode}. This control-plane/read-only command is allowed. Business writes remain blocked.'))
        raise SystemExit(0)
    if write_tool:
        emit_json(deny(
            f'Agent Loop Guard mode={mode}. Business mutation is blocked, but control-plane recovery is available. '
            'Use: python3 scripts/loopctl.py diagnose; then python3 scripts/loopctl.py resume --reason "operator resume" '
            '--clear-blocker --reset-transient when appropriate. Do not repeatedly retry the blocked tool.'
        ))
        raise SystemExit(0)

if write_tool and st.get('goal_status')=='active' and not task:
    emit_json(deny('No current task is selected in STATE.json')); raise SystemExit(0)

if tool_name=='apply_patch':
    paths=extract_patch_paths(command); root=project_root()
    for rel in paths:
        resolved=(root/rel).resolve()
        try: resolved.relative_to(root.resolve())
        except ValueError: emit_json(deny(f'Patch target escapes project root: {rel}')); raise SystemExit(0)
        if task and not path_allowed(rel,task): emit_json(deny(f'Patch target is not in current task allowed_write_paths: {rel}')); raise SystemExit(0)

update_alive(data,f'PreToolUse:{tool_name}')
emit_json(allow_context(f"Guard mode={mode}; current task={st.get('current_task_id')}. Keep writes within allowed_write_paths."))
