import importlib.util, json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
TPL=ROOT/'assets'/'project-template'
sys.path.insert(0,str(TPL/'scripts'))
from atomic_state import atomic_write_json
from loop_control import request_pause, resume


def state():
    return {'schema_version':2,'project_id':'p','run_id':'r','goal_status':'active','operational_state':'running','state_version':0,'control_epoch':0,'current_stage':'s','current_task_id':'t1','current_phase':'review','iteration':1,'stage_iteration':1,'task_attempt':1,'repair_attempt':0,'consecutive_failures':0,'no_progress_count':0,'last_failure_signature':None,'last_progress_fingerprint':None,'last_checkpoint':None,'last_completed_task':'t0','pause':{'request_id':None,'requested_at':None,'requested_by':None,'reason':None,'acknowledged_at':None,'resume_required':False,'previous_next_action':None},'blocker':{'code':None,'reason':None,'created_at':None,'recoverable':True},'next_action':'review t1','updated_at':'2026-01-01T00:00:00+00:00'}

def setup_project(tmp):
    (tmp/'00-control').mkdir(); (tmp/'scripts').mkdir(); (tmp/'.codex'/'hooks').mkdir(parents=True)
    atomic_write_json(tmp/'00-control'/'STATE.json',state()); atomic_write_json(tmp/'00-control'/'QUEUE.json',{'schema_version':1,'project_id':'p','tasks':[{'task_id':'t1','stage_id':'s','task_type':'review','title':'Review','priority':1,'depends_on':[],'status':'in_progress','attempts':1,'max_attempts':3,'input_files':[],'output_files':['out.md'],'acceptance_criteria':['reviewed'],'verification_commands':[],'review_required':True,'evidence_required':False,'allowed_write_paths':['out.md'],'blocker':None}]})
    atomic_write_json(tmp/'00-control'/'HEARTBEAT.json',{'last_alive_at':'2026-01-01T00:00:00+00:00','last_progress_at':'2026-01-01T00:00:00+00:00'})
    (tmp/'00-control'/'events.jsonl').write_text(''); (tmp/'00-control'/'CHECKPOINT.md').write_text('')
    for n in ['atomic_state.py','loop_control.py','loopctl.py','validate_state.py','validate_queue.py']:
        (tmp/'scripts'/n).write_text((TPL/'scripts'/n).read_text())
    for n in ['_common.py','pre_tool_use.py','stop_gate.py']:
        (tmp/'.codex'/'hooks'/n).write_text((TPL/'.codex'/'hooks'/n).read_text())

def run_hook(tmp,name,payload):
    return subprocess.run([sys.executable,str(tmp/'.codex'/'hooks'/name)],cwd=tmp,input=json.dumps(payload),text=True,capture_output=True)

def test_pause_blocks_business_but_allows_control(tmp_path):
    setup_project(tmp_path); request_pause(tmp_path,'test','test')
    denied=run_hook(tmp_path,'pre_tool_use.py',{'tool_name':'apply_patch','tool_input':{'command':'*** Update File: out.md'}})
    assert 'permissionDecision' in denied.stdout and 'deny' in denied.stdout
    allowed=run_hook(tmp_path,'pre_tool_use.py',{'tool_name':'Bash','tool_input':{'command':'python3 scripts/loopctl.py diagnose'}})
    assert 'permissionDecision' not in allowed.stdout
    assert 'control-plane' in allowed.stdout

def test_resume_preserves_current_task_and_phase(tmp_path):
    setup_project(tmp_path); original=json.loads((tmp_path/'00-control'/'STATE.json').read_text()); request_pause(tmp_path,'test','test'); before=json.loads((tmp_path/'00-control'/'STATE.json').read_text()); resume(tmp_path,'operator',reset_transient=True); after=json.loads((tmp_path/'00-control'/'STATE.json').read_text())
    assert after['operational_state']=='running'
    assert after['current_task_id']==before['current_task_id']
    assert after['current_phase']==before['current_phase']
    assert after['next_action']==original['next_action']
    assert not (tmp_path/'00-control'/'PAUSE_REQUESTED').exists()

def test_stop_hook_acknowledges_pause_without_continuation(tmp_path):
    setup_project(tmp_path); request_pause(tmp_path,'test','test')
    r=run_hook(tmp_path,'stop_gate.py',{})
    data=json.loads(r.stdout)
    assert data['continue'] is False
    assert 'decision' not in data
    st=json.loads((tmp_path/'00-control'/'STATE.json').read_text())
    assert st['operational_state']=='paused'


def test_invalid_state_fails_closed_but_allows_diagnose(tmp_path):
    setup_project(tmp_path)
    (tmp_path/'00-control'/'STATE.json').write_text('{}', encoding='utf-8')
    denied=run_hook(tmp_path,'pre_tool_use.py',{'tool_name':'apply_patch','tool_input':{'command':'*** Update File: out.md'}})
    assert 'permissionDecision' in denied.stdout and 'deny' in denied.stdout
    allowed=run_hook(tmp_path,'pre_tool_use.py',{'tool_name':'Bash','tool_input':{'command':'python3 scripts/loopctl.py diagnose'}})
    assert 'permissionDecision' not in allowed.stdout
