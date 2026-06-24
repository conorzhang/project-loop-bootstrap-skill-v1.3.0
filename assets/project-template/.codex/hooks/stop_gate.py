from _common import *

data=read_stdin_json()
try:
    st=state(); update_alive(data,'Stop'); mode=guard_mode(st)
    if st.get('operational_state')=='pause_pending':
        # Acknowledge without invoking a tool, so the control plane cannot deadlock itself.
        from pathlib import Path
        import sys
        sys.path.insert(0,str(project_root()/'scripts'))
        from loop_control import acknowledge_pause
        st=acknowledge_pause(project_root()); write_checkpoint('pause acknowledged by Stop Hook')
        emit_json({'continue':False,'stopReason':'Project pause acknowledged. Pause the Codex goal in the UI or with /goal pause.','systemMessage':'Control plane remains available through scripts/loopctl.py; no continuation was created.'})
        raise SystemExit(0)
    if mode in {'control_only','read_only'}:
        write_checkpoint(f'Stop in {mode} mode')
        emit_json({'continue':False,'stopReason':f'Project is in {mode} mode. Use loopctl diagnose/resume before /goal resume.','systemMessage':'Stop Hook ended the turn and did not create a continuation.'})
        raise SystemExit(0)
    issues=[]; last=st.get('last_completed_task')
    if last:
        task=task_by_id(last)
        if not task: issues.append(f'last_completed_task not found: {last}')
        elif task.get('status')!='completed': issues.append(f'last_completed_task status={task.get("status")}')
        else:
            ok,task_issues=completed_task_integrity(task)
            if not ok: issues.extend(task_issues)
    if issues:
        emit_json({'continue':False,'stopReason':'Loop integrity violation: '+'; '.join(issues),'systemMessage':'Repair disk state or evidence through the control plane before resuming.'})
    else:
        emit_json({'continue':True,'systemMessage':'Stop gate passed; no continuation created by this hook.'})
except SystemExit: raise
except Exception as exc:
    emit_json({'continue':False,'stopReason':f'Stop gate could not validate loop state: {exc}'})
