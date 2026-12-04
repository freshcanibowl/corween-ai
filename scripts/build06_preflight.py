"""Local offline readiness only; does not assert production security or Kiro use."""
from pathlib import Path
import json, sys
repo = Path(__file__).resolve().parents[1]
errors=[]
for rel in ['LICENSE','README.md','.kiro/settings/mcp.json','.kiro/specs','tests','aaf/mcp_server.py','evidence/KIRO_RUNTIME_RECEIPT_TEMPLATE.md']:
    if not (repo/rel).exists():errors.append('missing '+rel)
try:
    config=json.loads((repo/'.kiro/settings/mcp.json').read_text(encoding='utf-8'))
    assert 'coai-synthetic-readonly' in config['mcpServers']
except (OSError, ValueError, KeyError, AssertionError):errors.append('invalid mcp config')
ignore=(repo/'.gitignore').read_text(encoding='utf-8').splitlines()
if '.kiro' in [x.strip() for x in ignore]:errors.append('root .kiro ignored')
# Defensive scan for suspicious files, not a substitute for secret scanner.
for f in repo.rglob('*'):
    if f.is_file() and (f.name in ['.env','id_rsa','id_ed25519'] or f.suffix.lower() in ['.pem','.p12','.pfx','.key']):errors.append('review secret-like file '+str(f.relative_to(repo)))
if errors:
    for e in errors:print('NO_GO:',e)
    sys.exit(1)
print('BUILD06_LOCAL_PREFLIGHT=PASS')
print('REMOTE_OR_KIRO_VERIFICATION=NOT_PERFORMED')
