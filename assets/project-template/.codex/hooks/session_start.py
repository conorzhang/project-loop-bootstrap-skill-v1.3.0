from _common import *
data=read_stdin_json()
try:
    st=state(); task=current_task(); update_alive(data,'SessionStart'); mode=guard_mode(st); task_text=task.get('title') if task else 'none'
    context=(f'Disk-backed Agent Loop. goal_status={st.get("goal_status")}; operational_state={st.get("operational_state")}; guard_mode={mode}; current_stage={st.get("current_stage")}; current_task_id={st.get("current_task_id")}; current_task={task_text}; current_phase={st.get("current_phase")}; next_action={st.get("next_action")}. '
             'STATE.json and QUEUE.json are authoritative. If guard_mode is control_only, do not retry business tools; use scripts/loopctl.py status/diagnose/resume. PAUSE_REQUESTED is legacy and must be migrated, not treated as a second state source.')
    emit_json({'continue':True,'hookSpecificOutput':{'hookEventName':'SessionStart','additionalContext':context}})
except Exception as exc: emit_json({'continue':True,'systemMessage':f'Loop state could not be loaded: {exc}'})
