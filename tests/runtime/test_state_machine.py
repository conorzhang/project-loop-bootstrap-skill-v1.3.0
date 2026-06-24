from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'assets'/'project-template'/'scripts'))
from atomic_state import ValidationError, assert_status_transition, assert_operational_transition, validate_state

def state(**o):
 d={'schema_version':2,'project_id':'p','run_id':'r','goal_status':'ready','operational_state':'running','state_version':0,'control_epoch':0,'current_stage':'s','current_task_id':None,'current_phase':'precheck','iteration':0,'stage_iteration':0,'task_attempt':0,'repair_attempt':0,'consecutive_failures':0,'no_progress_count':0,'last_failure_signature':None,'last_progress_fingerprint':None,'last_checkpoint':None,'last_completed_task':None,'pause':{'request_id':None,'requested_at':None,'requested_by':None,'reason':None,'acknowledged_at':None,'resume_required':False,'previous_next_action':None},'blocker':{'code':None,'reason':None,'created_at':None,'recoverable':True},'next_action':'','updated_at':'x'};d.update(o);return d

def test_valid_state(): assert validate_state(state())==[]
def test_completed_project_cannot_have_current_task(): assert any('current_task_id' in e for e in validate_state(state(goal_status='completed',operational_state='completed',current_task_id='t')))
def test_completed_project_cannot_restart():
 try: assert_status_transition('completed','ready')
 except ValidationError:return
 raise AssertionError
def test_pause_transition_is_legal(): assert_operational_transition('running','pause_pending')
def test_direct_paused_to_running_is_illegal():
 try: assert_operational_transition('paused','running')
 except ValidationError:return
 raise AssertionError
