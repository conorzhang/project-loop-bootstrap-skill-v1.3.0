import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; TPL=ROOT/'assets'/'project-template'; sys.path.insert(0,str(TPL/'scripts'))
from atomic_state import atomic_write_json
from loop_control import migrate_legacy

def test_migrate_legacy_pause_and_remove_marker(tmp_path):
    c=tmp_path/'00-control'; c.mkdir(); (c/'events.jsonl').write_text('');
    old={'schema_version':1,'project_id':'p','run_id':'r','goal_status':'active','current_stage':'s','current_task_id':'t','current_phase':'review','iteration':1,'stage_iteration':1,'task_attempt':1,'repair_attempt':0,'consecutive_failures':0,'no_progress_count':0,'last_failure_signature':None,'last_progress_fingerprint':None,'last_checkpoint':None,'last_completed_task':None,'pause_requested':True,'blocked_reason':None,'next_action':'review','updated_at':'x'}
    atomic_write_json(c/'STATE.json',old); atomic_write_json(c/'QUEUE.json',{'schema_version':1,'project_id':'p','tasks':[]}); (c/'PAUSE_REQUESTED').write_text('legacy')
    st=migrate_legacy(tmp_path)
    assert st['schema_version']==2 and st['operational_state']=='paused'
    assert 'pause_requested' not in st
    assert not (c/'PAUSE_REQUESTED').exists()
    assert st['current_task_id']=='t' and st['current_phase']=='review'
