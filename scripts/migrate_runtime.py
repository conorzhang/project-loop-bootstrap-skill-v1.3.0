from __future__ import annotations
import argparse, json, shutil, sys
from datetime import datetime, timezone
from pathlib import Path
from install_runtime import install

def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument('--project-root',required=True); p.add_argument('--dry-run',action='store_true'); a=p.parse_args(); root=Path(a.project_root).expanduser().resolve(); manifest_path=root/'00-control'/'PROJECT_MANIFEST.json'
    if not manifest_path.exists(): raise SystemExit('Not a Loop project')
    manifest=json.loads(manifest_path.read_text(encoding='utf-8')); stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'); backup=root/'00-control'/'migration-backups'/stamp
    if a.dry_run: print('MIGRATION_DRY_RUN'); print(backup); return 0
    backup.mkdir(parents=True,exist_ok=True)
    for rel in ['.codex','scripts','00-control/STATE.json','00-control/WATCHDOG.json']:
        src=root/rel
        if src.is_dir(): shutil.copytree(src,backup/rel,dirs_exist_ok=True)
        elif src.exists(): (backup/rel).parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,backup/rel)
    install(root,force=True)
    # Use newly installed loopctl to migrate legacy state and remove marker.
    sys.path.insert(0,str(root/'scripts'))
    from loop_control import migrate_legacy
    migrate_legacy(root)
    version=(Path(__file__).resolve().parents[1]/'VERSION').read_text().strip(); manifest=json.loads(manifest_path.read_text())
    manifest['bootstrap_skill_version']=version; manifest['runtime_template_version']=version; manifest['runtime_schema_version']=2; manifest['updated_at']=datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (root/'00-control'/'MIGRATION_REPORT.md').write_text(f'# Runtime Migration\n\n- Version: {version}\n- Runtime schema: 2\n- Backup: {backup}\n- Legacy pause markers removed: yes\n- Dynamic task state preserved: yes\n',encoding='utf-8')
    print('RUNTIME_MIGRATED_V1_3'); return 0
if __name__=='__main__': raise SystemExit(main())
