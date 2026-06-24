import json,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];TPL=ROOT/'assets'/'project-template';sys.path.insert(0,str(TPL/'scripts'))
from atomic_state import atomic_write_json
from watchdog import inspect_project

def test_watchdog_does_not_modify_business_output(tmp_path):
 c=tmp_path/'00-control';c.mkdir();state=json.loads((TPL/'00-control'/'STATE.json.tpl').read_text().replace('{{PROJECT_ID}}','p').replace('{{RUN_ID}}','r').replace('{{CREATED_AT}}',datetime.now(timezone.utc).isoformat()));state['goal_status']='active';state['operational_state']='running';atomic_write_json(c/'STATE.json',state);atomic_write_json(c/'QUEUE.json',{'schema_version':1,'project_id':'p','tasks':[]});atomic_write_json(c/'HEARTBEAT.json',{'last_alive_at':datetime.now(timezone.utc).isoformat(),'last_progress_at':datetime.now(timezone.utc).isoformat()});atomic_write_json(c/'WATCHDOG.json',json.loads((TPL/'00-control'/'WATCHDOG.json.tpl').read_text()));(c/'locks').mkdir();out=tmp_path/'output';out.mkdir();f=out/'x.md';f.write_text('keep');inspect_project(tmp_path);assert f.read_text()=='keep'
