from pathlib import Path
import json, subprocess, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'assets'/'project-template'/'scripts'))
from atomic_state import atomic_write_json

def test_stop_hook_does_not_create_continuation(tmp_path):
    tpl=Path(__file__).resolve().parents[2]/'assets'/'project-template'; c=tmp_path/'00-control'; h=tmp_path/'.codex'/'hooks'; s=tmp_path/'scripts'; c.mkdir(); h.mkdir(parents=True); s.mkdir()
    for n in ['atomic_state.py','loop_control.py']:(s/n).write_text((tpl/'scripts'/n).read_text())
    for n in ['_common.py','stop_gate.py']:(h/n).write_text((tpl/'.codex'/'hooks'/n).read_text())
    st={'schema_version':2,'project_id':'p','run_id':'r','goal_status':'active','operational_state':'running','state_version':0,'control_epoch':0,'current_stage':'s','current_task_id':None,'current_phase':'precheck','iteration':0,'stage_iteration':0,'task_attempt':0,'repair_attempt':0,'consecutive_failures':0,'no_progress_count':0,'last_failure_signature':None,'last_progress_fingerprint':None,'last_checkpoint':None,'last_completed_task':None,'pause':{'request_id':None,'requested_at':None,'requested_by':None,'reason':None,'acknowledged_at':None,'resume_required':False,'previous_next_action':None},'blocker':{'code':None,'reason':None,'created_at':None,'recoverable':True},'next_action':'','updated_at':'x'}
    atomic_write_json(c/'STATE.json',st); atomic_write_json(c/'QUEUE.json',{'schema_version':1,'project_id':'p','tasks':[]}); atomic_write_json(c/'HEARTBEAT.json',{}); (c/'CHECKPOINT.md').write_text('')
    r=subprocess.run([sys.executable,str(h/'stop_gate.py')],cwd=tmp_path,text=True,capture_output=True)
    data=json.loads(r.stdout); assert r.returncode==0; assert data.get('continue') is True; assert 'decision' not in data
