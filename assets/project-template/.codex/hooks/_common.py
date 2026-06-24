from __future__ import annotations
import fnmatch, hashlib, json, os, re, shlex, tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

def utc_now(): return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
def project_root(): return Path(__file__).resolve().parents[2]
def control_path(name): return project_root()/'00-control'/name

def read_stdin_json():
    try:
        import sys; raw=sys.stdin.read(); return json.loads(raw) if raw.strip() else {}
    except Exception: return {}
def load_json(path, default=None):
    try: return json.loads(Path(path).read_text(encoding='utf-8'))
    except Exception:
        if default is not None: return default
        raise
def atomic_write_text(path,content):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); fd,tmp=tempfile.mkstemp(prefix=f'.{path.name}.',dir=path.parent); tp=Path(tmp)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f: f.write(content); f.flush(); os.fsync(f.fileno())
        os.replace(tp,path)
    finally:
        if tp.exists(): tp.unlink()
def write_json(path,data): atomic_write_text(path,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def append_jsonl(path,record):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a',encoding='utf-8') as f: f.write(json.dumps(record,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
def emit_json(data): print(json.dumps(data,ensure_ascii=False))
def state(): return load_json(control_path('STATE.json'),{})
def queue_data(): return load_json(control_path('QUEUE.json'),{'tasks':[]})
def heartbeat(): return load_json(control_path('HEARTBEAT.json'),{})
def current_task():
    st=state(); tid=st.get('current_task_id'); return next((t for t in queue_data().get('tasks',[]) if t.get('task_id')==tid),None) if tid else None
def task_by_id(tid): return next((t for t in queue_data().get('tasks',[]) if t.get('task_id')==tid),None) if tid else None

def update_alive(input_data,action):
    hb=heartbeat(); hb['session_id']=input_data.get('session_id',hb.get('session_id','')); hb['current_task_id']=state().get('current_task_id'); hb['last_alive_at']=utc_now(); hb['last_completed_action']=action; write_json(control_path('HEARTBEAT.json'),hb)
def output_fingerprint(task):
    if not task:return ''
    h=hashlib.sha256(); h.update(str(task.get('task_id','')).encode()); root=project_root()
    for rel in sorted(task.get('output_files',[])):
        p=(root/rel).resolve(); h.update(rel.encode()); h.update(p.read_bytes() if p.exists() and p.is_file() else b'<missing>')
    return h.hexdigest()
def update_progress_if_changed(task):
    hb=heartbeat(); fp=output_fingerprint(task); changed=bool(fp and fp!=hb.get('progress_fingerprint')); hb['last_alive_at']=utc_now()
    if changed: hb['last_progress_at']=utc_now(); hb['progress_fingerprint']=fp
    write_json(control_path('HEARTBEAT.json'),hb); return changed
def write_checkpoint(reason):
    st=state(); atomic_write_text(control_path('CHECKPOINT.md'), '# Checkpoint\n\n'+f"- Project ID: {st.get('project_id')}\n- Run ID: {st.get('run_id')}\n- Goal status: {st.get('goal_status')}\n- Operational state: {st.get('operational_state')}\n- Current stage: {st.get('current_stage')}\n- Current task: {st.get('current_task_id')}\n- Current phase: {st.get('current_phase')}\n- Last completed task: {st.get('last_completed_task')}\n- Next action: {st.get('next_action')}\n- Reason: {reason}\n- Updated at: {utc_now()}\n")

def guard_mode(st=None):
    st=st or state()
    if st.get('schema_version')!=2 or 'pause_requested' in st or not st.get('operational_state'): return 'control_only'
    if st.get('goal_status')=='completed' or st.get('operational_state')=='completed': return 'read_only'
    if st.get('goal_status') in {'blocked','budget_exhausted'} or st.get('operational_state') in {'pause_pending','paused','resume_pending','blocked'}: return 'control_only'
    return 'work'

def path_allowed(rel_path,task):
    if not task:return False
    rel=rel_path.replace('\\','/').lstrip('./')
    for pattern in task.get('allowed_write_paths',[]):
        n=str(pattern).replace('\\','/').lstrip('./')
        if rel==n or fnmatch.fnmatch(rel,n) or (n.endswith('/') and rel.startswith(n)): return True
    return False

def extract_patch_paths(command):
    out=[]
    for line in command.splitlines():
        for pat in [r'^\*\*\* (?:Update|Add|Delete) File:\s*(.+?)\s*$',r'^\+\+\+\s+b/(.+?)\s*$',r'^---\s+a/(.+?)\s*$']:
            m=re.match(pat,line)
            if m: out.append(m.group(1).strip())
    return out

def dangerous_shell_reason(command):
    checks=[(r'(^|\s)sudo(\s|$)','sudo is not allowed'),(r'\brm\s+-[^\n]*r[^\n]*f\b','recursive forced deletion is blocked'),(r'\bgit\s+reset\s+--hard\b','git reset --hard is blocked'),(r'\bgit\s+clean\s+-[^\n]*f','git clean -f is blocked'),(r'\bmkfs(?:\.|\s)','filesystem formatting is blocked'),(r'\bdd\s+if=','raw disk copy is blocked'),(r'\bshutdown\b|\breboot\b','system shutdown is blocked'),(r'\bchmod\s+-R\b|\bchown\s+-R\b','recursive permission changes are blocked')]
    low=command.lower()
    for pat,reason in checks:
        if re.search(pat,low): return reason
    return None

def shell_has_mutation_syntax(command): return any(x in command for x in ['>','<','&&','||',';','`','$(','\n'])
READ_ONLY_BINARIES={'pwd','ls','cat','head','tail','grep','rg','find','stat','wc','du','df'}
GIT_READ_SUBCOMMANDS={'status','diff','log','show','rev-parse'}
CONTROL_SCRIPTS={'loopctl.py','validate_state.py','validate_queue.py','validate_manifest.py','validate_dependencies.py','validate_coverage.py','validate_runtime.py','recover_project.py','status_report.py','loop_guard.py'}

def is_safe_control_command(command):
    if not command.strip() or shell_has_mutation_syntax(command): return False
    try: parts=shlex.split(command)
    except ValueError: return False
    if not parts:return False
    exe=Path(parts[0]).name
    if exe in READ_ONLY_BINARIES:return True
    if exe=='git' and len(parts)>1 and parts[1] in GIT_READ_SUBCOMMANDS:return True
    if exe in {'python','python3','py'}:
        i=1
        if exe=='py' and len(parts)>1 and parts[1]=='-3': i=2
        if len(parts)<=i:return False
        script=Path(parts[i]).name
        if script not in CONTROL_SCRIPTS:return False
        if script=='loopctl.py':
            allowed={'status','diagnose','validate','pause','acknowledge-pause','resume','block','migrate-legacy'}
            return any(p in allowed for p in parts[i+1:])
        return True
    return False

def deny(reason): return {'hookSpecificOutput':{'hookEventName':'PreToolUse','permissionDecision':'deny','permissionDecisionReason':reason}}
def allow_context(text): return {'hookSpecificOutput':{'hookEventName':'PreToolUse','additionalContext':text}}

def valid_review_result(path,expected_task_id=None):
    if not path.exists():return False,f'review output missing: {path}'
    try:data=load_json(path)
    except Exception as e:return False,f'invalid review JSON: {e}'
    required={'schema_version','task_id','reviewer','decision','major_issues','minor_issues','unsupported_claims','missing_coverage','required_fixes','evidence','reviewed_files','created_at'}
    missing=sorted(required-set(data))
    if missing:return False,'review output missing fields: '+', '.join(missing)
    if expected_task_id and data.get('task_id')!=expected_task_id:return False,'review task_id mismatch'
    if data.get('decision') not in {'pass','repair','blocked'}:return False,'invalid review decision'
    return True,''
def completed_task_integrity(task):
    issues=[]; root=project_root()
    for rel in task.get('output_files',[]):
        p=root/rel
        if not p.exists() or not p.is_file() or p.stat().st_size==0: issues.append(f'missing or empty output: {rel}')
    return not issues,issues
