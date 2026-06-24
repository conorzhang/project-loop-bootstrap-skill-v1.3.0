from _common import *
data=read_stdin_json()
try:
    changed=update_progress_if_changed(current_task()); update_alive(data,'PostToolUse')
    emit_json({'hookSpecificOutput':{'hookEventName':'PostToolUse','additionalContext':f'Progress fingerprint changed={changed}.'}})
except Exception as exc: emit_json({'systemMessage':f'PostToolUse logging failed: {exc}'})
