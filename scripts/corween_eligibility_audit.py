"""Conservative local official-eligibility publication preflight.

No automatic eligibility certification, Kiro attestation, or GitHub publication.
Never prints matched secrets. Does not follow symbolic links.
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PROVENANCE = 'docs/hackathon-build/origin-ledger.csv'
REQUIRED = (
    'README.md', 'LICENSE', '.kiro/settings/mcp.json',
    '.kiro/hooks/run-tests.json', '.kiro/steering/corween-product.md',
    '.kiro/specs/corween-ai-native-sprint/requirements.md',
    '.kiro/specs/corween-ai-native-sprint/design.md',
    '.kiro/specs/corween-ai-native-sprint/tasks.md',
    'aaf/managed_record.py', 'aaf/reviewer.py', 'aaf/mcp_server.py',
    'kiro_tasks/acceptance/test_timeline_filter_acceptance.py',
    PROVENANCE,
)
UNVERIFIED = {'', 'TO_VERIFY', 'PENDING', 'UNKNOWN', 'UNVERIFIED', 'TBD', 'N/A'}
SENSITIVE_PATH_PATTERNS = (
    re.compile(r'(^|/)\.coai-local(/|$)'),
    re.compile(r'(^|/)\.env(?:\.|$)'),
    re.compile(r'(^|/)(?:native-private|native-proof)(/|$)'),
    re.compile(r'\.(?:sqlite3?|db)$', re.I),
    re.compile(r'(^|/)(?:id_rsa|id_ed25519)$'),
    re.compile(r'\.(?:pem|p12|pfx|key)$', re.I),
)
TEXT_SECRET_PATTERNS = (
    re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
    re.compile(r'(?i)\b(?:ghp_|github_pat_|sk-proj-)[A-Za-z0-9_\-]{12,}'),
    re.compile(r'(?im)^\s*(?:COAI_DEMO_APPROVER_TOKEN|GITHUB_TOKEN|OPENAI_API_KEY)\s*[=:]\s*[^\s#]{8,}'),
)
TEXT_TYPES = {'.py', '.ps1', '.md', '.txt', '.json', '.yml', '.yaml', '.csv', '.toml', '.html', '.js', '.css', '.sh'}

def inspect(root=ROOT):
    root = Path(root)
    missing = [name for name in REQUIRED if not (root / name).is_file()]
    provenance_issues = []
    ledger = root / PROVENANCE
    if ledger.is_file():
        try:
            with ledger.open(encoding='utf-8-sig', newline='') as fh:
                rows = list(csv.DictReader(fh))
            if not rows:
                provenance_issues.append('empty_origin_ledger')
            fields = ('component', 'source_path', 'first_created_utc', 'source_origin',
                      'preexisting_material_used', 'license_or_permission',
                      'verification_reference', 'status')
            for n, row in enumerate(rows, start=2):
                if any(field not in row for field in fields):
                    provenance_issues.append('invalid_ledger_header')
                    break
                if any(str(row.get(field) or '').strip().upper() in UNVERIFIED
                       for field in fields):
                    provenance_issues.append(f'unverified_origin_row_{n}')
        except (OSError, ValueError, csv.Error, UnicodeError):
            provenance_issues.append('unreadable_origin_ledger')

    unsafe_paths = []
    sensitive_content = []
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            unsafe_paths.append(path.relative_to(root).as_posix())
            continue
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(pattern.search(rel) for pattern in SENSITIVE_PATH_PATTERNS):
            unsafe_paths.append(rel)
            continue
        if path.suffix.lower() not in TEXT_TYPES or path.stat().st_size > 2_000_000:
            continue
        try:
            contents = path.read_text(encoding='utf-8')
        except (UnicodeError, OSError):
            continue
        if any(pattern.search(contents) for pattern in TEXT_SECRET_PATTERNS):
            sensitive_content.append(rel)
    cfg_issues = []
    config = root / '.kiro/settings/mcp.json'
    if config.is_file():
        try:
            obj = json.loads(config.read_text(encoding='utf-8-sig'))
            servers = obj['mcpServers']
            if not isinstance(servers, dict) or not servers:
                cfg_issues.append('missing_mcp_servers')
            for val in servers.values():
                if val.get('autoApprove'):
                    cfg_issues.append('unsafe_auto_approval')
                serial = json.dumps(val)
                if re.search(r'[A-Za-z]:[\\/]|/Users/[^/]+|/home/[^/]+', serial):
                    cfg_issues.append('machine_specific_mcp_path')
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            cfg_issues.append('invalid_mcp_config')
    failures = bool(missing or provenance_issues or unsafe_paths or sensitive_content or cfg_issues)
    return {
        'schema': 'corween-eligibility-preflight-v1',
        'gate': 'NO_GO' if failures else 'READY_FOR_MANUAL_REVIEW',
        'missing_required_files': missing,
        'origin_ledger_issues': provenance_issues,
        'private_or_symlink_paths': unsafe_paths,
        'possible_secret_file_paths': sensitive_content,
        'mcp_config_issues': cfg_issues,
        'native_kiro_verified': False,
        'official_new_project_eligibility_verified': False,
        'remote_github_verified': False,
        'limitations': 'Static local checks only. A clean report is not an official eligibility ruling, a Kiro execution receipt, or a GitHub publish receipt.'
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, help='Optional local JSON output outside public repository')
    args = parser.parse_args()
    report = inspect(args.root)
    payload = json.dumps(report, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding='utf-8')
    print(payload)
    return 0 if report['gate'] == 'READY_FOR_MANUAL_REVIEW' else 2

if __name__ == '__main__':
    raise SystemExit(main())
