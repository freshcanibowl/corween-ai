"""Report public release readiness without modifying the repository."""
from __future__ import annotations
import json, pathlib, re, hashlib, datetime
try:
    from scripts.check_kiro_public_config import audit
except ModuleNotFoundError:
    from check_kiro_public_config import audit

ROOT=pathlib.Path(__file__).resolve().parent.parent
REQUIRED=["README.md","LICENSE",".kiro/settings/mcp.json",".kiro/hooks/run-tests.json",".kiro/specs/judge-managed-record-firewall/tasks.md","aaf/mcp_server.py","aaf/reviewer.py","aaf/managed_record.py",".github/workflows/pages.yml","site/index.html"]

def inspect(root=ROOT):
    root=pathlib.Path(root)
    missing=[name for name in REQUIRED if not (root/name).is_file()]
    config=root/'.kiro/settings/mcp.json'
    issues=[]
    if config.is_file():
        try: issues=audit(config)
        except (ValueError,TypeError) as err:issues.append('invalid_mcp_json: '+str(err))
    if config.is_file():
        try:
            srv=json.loads(config.read_text(encoding='utf-8-sig'))['mcpServers']['coai-synthetic-readonly']
            if srv.get('autoApprove'):issues.append('mcp_autoApprove_must_be_empty')
        except (KeyError,ValueError,TypeError) as e:issues.append('invalid_mcp_server: '+str(e))
    if (root/'.coai-local').exists():
        local_exists=True
    else: local_exists=False
    return {'gate':'NO_GO' if missing or issues else 'READY_FOR_MANUAL_REVIEW',
      'missing_required_files':missing,'publication_config_issues':issues,
      'untracked_local_evidence_dir_exists':local_exists,
      'limits':['Does not prove authorization or licensing','Does not prove Kiro native execution', 'Does not prove remote GitHub or Pages deployment','Never publish .coai-local; inspect staged files manually']}

if __name__=='__main__':
    print(json.dumps(inspect(),indent=2))
