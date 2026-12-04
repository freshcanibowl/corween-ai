"""Local PostFileSave test runner; receipts are NOT proof of Kiro provenance."""
from __future__ import annotations
import datetime, hashlib, json, os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEST = ROOT / ".coai-local" / "native-proof" / "hook-events"


def parse_event(raw: str) -> dict:
    """Record only nonsensitive event metadata; never persist raw stdin."""
    try:
        value = json.loads(raw) if raw.strip() else {}
    except (ValueError, TypeError):
        value = {}
    if not isinstance(value, dict):
        value = {}
    # We record keys but not values: Kiro event schemas may evolve.
    return {"event_keys": sorted(str(k)[:64] for k in value.keys())[:32],
            "event_json_received": bool(raw.strip())}


def run_hook(*, raw_event: str, root: pathlib.Path = ROOT,
             output_dir: pathlib.Path | None = None,
             executable: str = sys.executable) -> dict:
    root = pathlib.Path(root).resolve()
    output_dir = pathlib.Path(output_dir or root / ".coai-local/native-proof/hook-events")
    output_dir.mkdir(parents=True, exist_ok=True)
    when = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    cmd = [executable, '-m', 'unittest', 'discover', '-s', 'tests', '-q']
    p = subprocess.run(cmd, cwd=root, text=True, capture_output=True, timeout=90)
    log = (p.stdout + '\n' + p.stderr)[-25000:]
    log_file = output_dir / f'hook-{when}.test-output.txt'
    log_file.write_text(log, encoding='utf-8')
    event = {"schema": "coai-hook-local-v1", "captured_at_utc": when,
             "source_claim": "command_invoked; caller_not_authenticated",
             "event_metadata": parse_event(raw_event),
             "test_command": 'python -m unittest discover -s tests -q',
             "test_exit_code": p.returncode,
             "test_log_sha256": hashlib.sha256(log.encode('utf-8')).hexdigest(),
             "test_log_file": log_file.name,
             "warning": "This receipt cannot prove Kiro caused the invocation; review IDE session and actual hook panel."}
    (output_dir / f'hook-{when}.json').write_text(json.dumps(event, indent=2) + '\n', encoding='utf-8')
    return event


def main() -> int:
    raw = sys.stdin.read(100000)
    try:
        receipt = run_hook(raw_event=raw)
    except Exception as e:
        print(f'COAI_HOOK_LOCAL_RUN_FAILED: {type(e).__name__}: {e}', file=sys.stderr)
        return 1
    print('COAI_HOOK_LOCAL_TEST=' + ('PASS' if receipt['test_exit_code'] == 0 else 'FAIL'))
    print('COAI_HOOK_PROVENANCE=UNVERIFIED')
    return 0 if receipt['test_exit_code'] == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
