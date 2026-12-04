"""CorWeen Build 04 local red/green evidence gate.

This program DOES NOT attest that Kiro ran. Preserve native IDE evidence separately.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REPORT_DIR = REPO / '.coai-local' / 'build04'
NATIVE_DIR = REPO / '.coai-local' / 'native-proof'
PROVENANCE = REPO / 'docs/hackathon-build/origin-ledger.csv'
NATIVE_FILES = ('kiro_spec_session.txt', 'kiro_hook_output.txt', 'kiro_mcp_response.json', 'kiro_development_notes.md')


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_suite(directory: str):
    argv = [sys.executable, '-m', 'unittest', 'discover', '-s', directory, '-p', 'test_*.py', '-v']
    completed = subprocess.run(argv, cwd=REPO, capture_output=True, text=True, timeout=180)
    output = completed.stdout + completed.stderr
    match = re.search(r'Ran\s+(\d+)\s+tests?', output)
    fail_match = re.search(r'FAILED\s+\(([^)]+)\)', output)
    failures = 0
    errors = 0
    if fail_match:
        f = re.search(r'failures=(\d+)', fail_match.group(1))
        e = re.search(r'errors=(\d+)', fail_match.group(1))
        failures = int(f.group(1)) if f else 0
        errors = int(e.group(1)) if e else 0
    return {
        'returncode': completed.returncode,
        'tests_run': int(match.group(1)) if match else None,
        'failures': failures,
        'errors': errors,
        'output_sha256': sha256(output.encode('utf-8')),
        'output': output,
    }


def native_status():
    result = {'baseline_exists': (NATIVE_DIR / 'pre_kiro_baseline.json').is_file()}
    result['native_files_present'] = {name: (NATIVE_DIR / name).is_file() and (NATIVE_DIR / name).stat().st_size > 0 for name in NATIVE_FILES}
    result['native_origin_authenticated'] = False  # never infer origin from local file presence
    return result


def provenance_status(path=PROVENANCE):
    if not path.exists():
        return {'gate': 'NO_GO', 'reason': 'missing_provenance_ledger'}
    with path.open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return {'gate': 'NO_GO', 'reason': 'empty_provenance_ledger'}
    incomplete = [row.get('component', 'unknown') for row in rows if any(
        not row.get(col, '').strip() or row[col].strip().upper() in {'TO_VERIFY', 'PENDING', 'UNKNOWN'}
        for col in ('first_created_utc', 'source_origin', 'license_or_permission', 'verification_reference', 'status')
    )]
    return {'gate': 'PENDING' if incomplete else 'READY_FOR_MANUAL_REVIEW', 'total': len(rows), 'incomplete': incomplete}


def evaluate(mode, regression, acceptance, native, provenance):
    regression_green = regression['returncode'] == 0 and regression['tests_run'] is not None
    acceptance_green = acceptance['returncode'] == 0 and acceptance['tests_run'] == 8
    acceptance_red_expected = acceptance['tests_run'] == 8 and acceptance['returncode'] != 0 and acceptance['failures'] > 0
    if mode == 'baseline':
        gate = 'LOCAL_RED_BASELINE_PASS' if regression_green and acceptance_red_expected else 'NO_GO'
        reason = 'expected_test_first_baseline' if gate != 'NO_GO' else 'unexpected_baseline_result'
    else:
        if not regression_green:
            gate, reason = 'NO_GO', 'regression_not_green'
        elif not acceptance_green:
            gate, reason = 'NO_GO', 'acceptance_not_green'
        elif not native['baseline_exists']:
            gate, reason = 'NO_GO', 'missing_pre_kiro_baseline'
        elif not all(native['native_files_present'].values()):
            gate, reason = 'NO_GO', 'missing_kiro_evidence_files'
        else:
            gate, reason = 'MANUAL_REVIEW_REQUIRED', 'native_origin_unverified'
    return {'gate':gate, 'reason':reason, 'regression_green':regression_green,
            'acceptance_green':acceptance_green, 'acceptance_red_expected':acceptance_red_expected,
            'provenance_gate':provenance['gate'], 'kiro_native_gate':'PENDING'}


def main():
    parser = argparse.ArgumentParser(description='Local test-first check, not a Kiro runtime attestation')
    parser.add_argument('mode', choices=['baseline', 'postkiro'])
    args = parser.parse_args()
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    suites = {'regression': run_suite('tests'), 'acceptance': run_suite('kiro_tasks/acceptance')}
    for name, result in suites.items():
        (REPORT_DIR / f'{args.mode}_{name}.log').write_text(result['output'], encoding='utf-8')
    sanitized = {k: {p:v for p,v in result.items() if p != 'output'} for k,result in suites.items()}
    report = {'schema':'corween-build04-local-gate-v1', 'mode':args.mode,
              'generated_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
              'suites': sanitized, 'native':native_status(), 'provenance':provenance_status()}
    report['evaluation'] = evaluate(args.mode, suites['regression'], suites['acceptance'], report['native'], report['provenance'])
    report['scope_notice'] = 'Local Python tests only. Real Kiro Spec-to-Code, Hook and MCP calls require independent native IDE review.'
    report_file = REPORT_DIR / f'{args.mode}_report.json'
    report_file.write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(json.dumps({'report':str(report_file), 'evaluation':report['evaluation'], 'test_counts':{name:v['tests_run'] for name,v in sanitized.items()}}, indent=2))
    return 0 if report['evaluation']['gate'] in ('LOCAL_RED_BASELINE_PASS','MANUAL_REVIEW_REQUIRED') else 1


if __name__ == '__main__':
    sys.exit(main())
