"""Conservative local preflight: not a security certification or proof of deployment."""
from pathlib import Path
import re, sys
root=Path(__file__).resolve().parents[1]
issues=[]
required=['LICENSE','README.md','site/index.html','site/app.js','.github/workflows/pages.yml','.kiro/settings/mcp.json','.kiro/steering/security.md']
for rel in required:
    if not (root/rel).is_file(): issues.append('MISSING:'+rel)
for p in root.rglob('*'):
    if not p.is_file(): continue
    rel=p.relative_to(root).as_posix()
    if any(part in {'.git','.venv','node_modules','__pycache__'} for part in p.relative_to(root).parts): continue
    if re.search(r'(^|/)(\.env(?:\..+)?|id_rsa|id_ed25519)$|\.(pem|p12|pfx|key)$',rel,re.I):
        if not rel.endswith('.env.example'): issues.append('SECRET_FILENAME:'+rel)
    if p.stat().st_size>5_000_000: issues.append('LARGE_FILE:'+rel)
    if p.suffix.lower() in {'.py','.js','.json','.md','.yml','.yaml','.ps1','.html','.css','.txt'}:
        try: s=p.read_text('utf-8')
        except UnicodeError: issues.append('TEXT_DECODE_FAILED:'+rel); continue
        for pattern in [r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'gh[pousr]_[A-Za-z0-9_]{30,}',r'sk-proj-[A-Za-z0-9_-]{15,}',r'AKIA[0-9A-Z]{16}']:
            if re.search(pattern,s): issues.append('POSSIBLE_CREDENTIAL:'+rel);break
if issues:
    print('BUILD12_PUBLIC_PREFLIGHT=NO_GO')
    for item in issues: print(item)
    sys.exit(1)
print('BUILD12_PUBLIC_PREFLIGHT=PASS')
print('LIMITATION=Pattern scan only; manual review still mandatory')
