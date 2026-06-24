import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; TPL=ROOT/'assets'/'project-template'; sys.path.insert(0,str(TPL/'scripts'))
from atomic_state import atomic_write_json
from watchdog import check_once, apply

def base_state():
    return {'schema_version':2,'project_id':'p','run_id':'r','goal_status':'active','operational_state':'running','state_version':0,'control_epoch':0,'current_stage':'s','current_task_id':'t','current_phase':'execute','iteration':1,'stage_iteration':1,'task_attempt':1,'repair_attempt':0,'consecutive_failures':0,'no_progress_count':0,'last_failure_signature':None,'last_progress_fingerprint':None,'last_checkpoint':None,'last_completed_task':None,'pause':{'request_id':None,'requested_at':None,'requested_by':None,'reason':None,'acknowledged_at':None,'resume_required':False},'blocker':{'code':None,'reason':None,'created_at':None,'recoverable':True},'next_action':'work','updated_at':'2026-01-01T00:00:00+00:00'}
def setup(tmp):
    c=tmp/'00-control'; c.mkdir(); atomic_write_json(c/'STATE.json',base_state()); atomic_write_json(c/'QUEUE.json',{'schema_version':1,'project_id':'p','tasks':[]}); atomic_write_json(c/'HEARTBEAT.json',{'last_alive_at':(datetime.now(timezone.utc)-timedelta(hours=2)).isoformat(),'last_progress_at':(datetime.now(timezone.utc)-timedelta(hours=3)).isoformat()}); atomic_write_json(c/'WATCHDOG.json',json.loads((TPL/'00-control'/'WATCHDOG.json.tpl').read_text())); atomic_write_json(c/'WATCHDOG_STATUS.json',{'schema_version':1,'checked_at':None,'status':'not_started','diagnostics':[],'last_event_fingerprint':None}); (c/'events.jsonl').write_text(''); (c/'failures.jsonl').write_text(''); (c/'locks').mkdir()
def test_stale_heartbeat_only_warns(tmp_path):
    setup(tmp_path); d=check_once(tmp_path); assert d and all(x['action']=='warn' for x in d); apply(tmp_path,d); st=json.loads((tmp_path/'00-control'/'STATE.json').read_text()); assert st['operational_state']=='running'
def test_no_progress_requests_pause_without_marker(tmp_path):
    setup(tmp_path); st=json.loads((tmp_path/'00-control'/'STATE.json').read_text()); st['no_progress_count']=3; atomic_write_json(tmp_path/'00-control'/'STATE.json',st); d=check_once(tmp_path); assert any(x['action']=='pause' for x in d); apply(tmp_path,d); st=json.loads((tmp_path/'00-control'/'STATE.json').read_text()); assert st['operational_state']=='pause_pending'; assert not (tmp_path/'00-control'/'PAUSE_REQUESTED').exists()
