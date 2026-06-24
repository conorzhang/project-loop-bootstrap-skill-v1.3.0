import json,tempfile,unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
from init_project import initialize

class WatchdogTest(unittest.TestCase):
 def test_stale_progress_is_warning_not_pause(self):
  with tempfile.TemporaryDirectory() as td:
   base=Path(td);task=base/'task.md';task.write_text('# Task\n');project=base/'project';initialize(project,'Test','general',task)
   sys.path.insert(0,str(project/'scripts'));from watchdog import check_once,apply
   sp=project/'00-control'/'STATE.json';st=json.loads(sp.read_text());st['goal_status']='active';st['operational_state']='running';sp.write_text(json.dumps(st))
   hp=project/'00-control'/'HEARTBEAT.json';hb=json.loads(hp.read_text());hb['last_progress_at']=(datetime.now(timezone.utc)-timedelta(hours=3)).isoformat();hp.write_text(json.dumps(hb))
   d=check_once(project);self.assertTrue(any(x['code']=='stale_progress' and x['action']=='warn' for x in d));apply(project,d);updated=json.loads(sp.read_text());self.assertEqual(updated['operational_state'],'running');self.assertFalse((project/'00-control'/'PAUSE_REQUESTED').exists())
if __name__=='__main__':unittest.main()
