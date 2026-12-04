"""Conservative offline publishing preflight; not a security certification."""
from pathlib import Path
import re, sys, subprocess, json
root=Path(__file__).resolve().parents[1]
required=['README.md','LICENSE','.kiro/settings/mcp.json','.kiro/specs/approval-workflow/requirements.md','site/index.html','site/app.js','site/style.css','.github/workflows/pages.yml','docs/BUILD09_RELEASE_RUNBOOK.md']
errors=[]
for name in required:
    if not (root/name).is_file(): errors.append('missing '+name)
forbidden_extensions={'.pem','.p12','.pfx','.key','.sqlite','.db'}
for p in root.rglob('*'):
    if not p.is_file(): continue
    if '__pycache__' in p.parts or p.suffix=='.pyc': continue
    rel=p.relative_to(root).as_posix()
    if p.suffix.lower() in forbidden_extensions: errors.append('sensitive file type: '+rel)
    if p.name=='.env' or (p.name.startswith('.env.') and p.name!='.env.example'):errors.append('environment file: '+rel)
    if p.stat().st_size>5_000_000:errors.append('oversized file: '+rel)
    if p.suffix.lower() in {'.py','.js','.json','.yml','.yaml','.md','.ps1','.html'}:
        s=p.read_text('utf-8',errors='replace')
        if re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',s): errors.append('private key marker: '+rel)
        if re.search(r'(?i)(?:sk-proj|ghp_|github_pat_|AKIA)[A-Za-z0-9_\-]{12,}',s): errors.append('credential-like string: '+rel)
config=root/'.kiro/settings/mcp.json'
if config.is_file():
    obj=json.loads(config.read_text('utf-8'))
    if 'coai-synthetic-readonly' not in obj.get('mcpServers',{}):errors.append('missing synthetic MCP')
if (root/'site/app.js').is_file():
    js=(root/'site/app.js').read_text()
    for needle in ('fetch(', 'localStorage', 'sessionStorage'):
        if needle in js:errors.append('browser demo may access external or persistent data: '+needle)
if (root/'.gitignore').is_file() and '.kiro/' in (root/'.gitignore').read_text().splitlines():errors.append('.kiro ignored')
print('BUILD09_RELEASE_PREFLIGHT='+('PASS' if not errors else 'FAIL'))
for issue in errors:print('CHECK_FAILURE='+issue)
print('NOTE=Static heuristic scan only; review source, dependencies, git history and licenses manually')
sys.exit(1 if errors else 0)
