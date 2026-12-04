"""Fail-closed review of an export directory or ZIP's publishable file content.

Does not certify source provenance, event eligibility, Kiro execution, or cloud CI.
Exit 0 means no known sensitive paths or secret patterns were detected.
"""
from __future__ import annotations
import argparse
import io
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile

# Match security-sensitive files even when they are nested inside the release root.
UNSAFE_PARTS = {'.git', '.coai-local', '.venv', 'node_modules', '__pycache__', 'native-private', 'native-proof'}
UNSAFE_EXACT = {'.env', '.npmrc', '.pypirc', '.netrc', 'id_rsa', 'id_ed25519'}
UNSAFE_SUFFIXES = ('.sqlite', '.sqlite3', '.db', '.pem', '.p12', '.pfx', '.key', '.pyc')
SECRET_REGEX = [
    re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
    re.compile(rb'(?i)\b(?:ghp_|github_pat_|sk-proj-)[A-Za-z0-9_\-]{12,}'),
    re.compile(rb'(?im)^\s*(?:COAI_DEMO_APPROVER_TOKEN|GITHUB_TOKEN|OPENAI_API_KEY)\s*[=:]\s*[^\s#]{8,}'),
]
SCAN_EXTENSIONS = {'.py','.ps1','.md','.txt','.json','.yml','.yaml','.csv','.toml','.html','.js','.css','.sh','.cmd','.env'}
REQUIRED = {'LICENSE', 'README.md', '.kiro/settings/mcp.json', 'aaf/managed_record.py',
            'aaf/reviewer.py', 'tests/test_audit_fail_closed.py', 'RUN-JUDGE-LAB.cmd'}
MAX_TEXT = 2_000_000

def unsafe_name(name: str) -> bool:
    path = PurePosixPath(name.replace('\\','/'))
    parts = path.parts
    return (not parts or path.is_absolute() or '..' in parts
            or any(part in UNSAFE_PARTS for part in parts)
            or any(part in UNSAFE_EXACT or part.startswith('.env.') for part in parts)
            or path.name.lower().endswith(UNSAFE_SUFFIXES))

def audit_directory(root: Path) -> dict:
    root = root.resolve()
    issues = []
    seen = set()
    for p in sorted(root.rglob('*')):
        rel = p.relative_to(root).as_posix()
        if p.is_symlink():
            issues.append('SYMLINK:'+rel)
            continue
        if not p.is_file():
            continue
        seen.add(rel)
        if unsafe_name(rel):
            issues.append('UNSAFE_PATH:'+rel)
            continue
        if p.suffix.lower() in SCAN_EXTENSIONS and p.stat().st_size <= MAX_TEXT:
            b = p.read_bytes()
            if any(rx.search(b) for rx in SECRET_REGEX):
                issues.append('SECRET_PATTERN:'+rel)
    issues.extend('MISSING:'+rel for rel in sorted(REQUIRED - seen))
    return {'gate':'PASS' if not issues else 'FAIL','issues':issues,'files_checked':len(seen)}

def audit_zip(path: Path) -> dict:
    issues=[]; seen=set()
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            issues.append('INVALID_ZIP_CRC')
        entries=[i for i in z.infolist() if not i.is_dir()]
        names=[i.filename.replace('\\','/') for i in entries]
        prefix = ''
        if names and all('/' in n for n in names):
            common = names[0].split('/',1)[0]+'/'
            if all(n.startswith(common) for n in names):prefix=common
        for info in entries:
            rel=info.filename.replace('\\','/')
            if prefix:rel=rel[len(prefix):]
            seen.add(rel)
            if info.external_attr >> 16 & 0o170000 == 0o120000:
                issues.append('SYMLINK:'+rel)
                continue
            if unsafe_name(rel):
                issues.append('UNSAFE_PATH:'+rel)
                continue
            if PurePosixPath(rel).suffix.lower() in SCAN_EXTENSIONS and info.file_size<=MAX_TEXT:
                if any(rx.search(z.read(info)) for rx in SECRET_REGEX):
                    issues.append('SECRET_PATTERN:'+rel)
        issues.extend('MISSING:'+rel for rel in sorted(REQUIRED-seen))
    return {'gate':'PASS' if not issues else 'FAIL','issues':issues,'files_checked':len(seen)}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('candidate',type=Path,help='Repository root directory or release ZIP')
    args=parser.parse_args()
    try:
        result=audit_directory(args.candidate) if args.candidate.is_dir() else audit_zip(args.candidate)
    except (OSError,zipfile.BadZipFile,RuntimeError,ValueError) as exc:
        print('RELEASE_CONTENT_GATE=FAIL unreadable_release_candidate='+type(exc).__name__)
        return 2
    print('RELEASE_CONTENT_GATE='+result['gate']+' files_checked='+str(result['files_checked']))
    for issue in result['issues']:
        print('ISSUE='+issue) # paths only; never secret contents
    print('KIRO_NATIVE=NOT_ATTESTED NEW_PROJECT_ELIGIBILITY=NOT_ATTESTED GITHUB_PUBLISHED=NOT_ATTESTED')
    return 0 if result['gate']=='PASS' else 2

if __name__=='__main__':raise SystemExit(main())
