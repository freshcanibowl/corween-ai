from pathlib import Path
import subprocess,sys
p=Path(__file__).resolve().parents[1]
required=['site/index.html','site/app.js','site/style.css','.github/workflows/pages.yml','.kiro/settings/mcp.json','LICENSE','docs/BUILD08_RELEASE.md']
for name in required:
    assert (p/name).is_file(),f'Missing: {name}'
html=(p/'site/index.html').read_text()
js=(p/'site/app.js').read_text()
assert 'Browser-only interactive simulation' in html
assert 'crypto.subtle.digest' in js
assert 'mock_reminder' in js and 'external_effect:false' in js
assert not any(s in js for s in ['fetch(', 'localStorage','sessionStorage','http://','https://'])
assert '/static/' not in html
assert (p/'.github/workflows/pages.yml').read_text().count('upload-pages-artifact')==1
if subprocess.run(['node','--check',str(p/'site/app.js')],capture_output=True).returncode != 0:
    raise RuntimeError('JS syntax invalid')
print('BUILD08_STATIC_DEMO_GATE=PASS')
print('BUILD08_PUBLIC_RELEASE_GATE=PENDING')
