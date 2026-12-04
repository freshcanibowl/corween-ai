"""Dependency-free CI gate for the real synthetic execution engine.

Passes only when core regression tests pass. It deliberately does not mark
native Kiro IDE, event-filter acceptance, organizer eligibility or publication
as successful; those require separate externally observed evidence.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    ROOT / 'LICENSE',
    ROOT / '.kiro/settings/mcp.json',
    ROOT / 'aaf/managed_record.py',
    ROOT / 'tests/test_audit_fail_closed.py',
)


def main() -> int:
    missing = [str(path.relative_to(ROOT)) for path in REQUIRED if not path.is_file()]
    if missing:
        print('CI_SECURITY_GATE=FAIL missing=' + ','.join(missing), flush=True)
        return 2
    with tempfile.TemporaryDirectory(prefix='corween-ci-') as temp:
        env = dict(os.environ)
        # Never inherit a developer's local database or demo token.
        env.pop('COAI_DEMO_APPROVER_TOKEN', None)
        env['COAI_TRUSTED_DB'] = str(Path(temp) / 'isolated.sqlite3')
        cmd = [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-q']
        print('CI_SECURITY_GATE=RUN baseline security regression', flush=True)
        run = subprocess.run(cmd, cwd=ROOT, env=env, check=False)
        if run.returncode:
            print('CI_SECURITY_GATE=FAIL regression', flush=True)
            return run.returncode
    print('CI_SECURITY_GATE=PASS regression_only', flush=True)
    print('KIRO_NATIVE=PENDING_OR_UNVERIFIED; NEW_PROJECT_ELIGIBILITY=PENDING; PUBLIC_RELEASE=NOT_ATTESTED', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
