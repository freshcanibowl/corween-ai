# CorWeen AI — Build 19: Audit Fail-Closed Security Fix

## Reproduced vulnerability in Build 17
After approving an action, modifying the SHA-256 hash of the first `managed_events` row caused `ManagedRecordFirewall.verify()` to return `valid=False`, but `execute()` still changed the synthetic record (from version 1 to version 2). This was a correctness/security gap in the local prototype: audit integrity failures were not enforced as write-time gates.

## Fix
`aaf/managed_record.py` now revalidates the **entire existing SQLite audit hash chain** inside each `BEGIN IMMEDIATE` transaction **before** `propose`, `approve`, or `execute` mutates state. If a chain link, sequence, previous hash, or JSON payload is invalid, it raises `GateError` and rolls back. Validation and mutation are protected by one SQLite write transaction.

## Independent verification
* 150/150 existing+new Python unit tests PASS (including four new tests in `tests/test_audit_fail_closed.py`).
* The Kiro-reserved Timeline Filter acceptance is still 2/8 PASS and 6/8 FAIL; it was not implemented by this build.
* Windows executable UI has not been tested on a physical Windows system here. The old Build 17 10/10 live-HTTP receipt applied to the **previous** package and should not be misrepresented as a new Build 19 runtime test.

## Security limits
SQLite remains local and writable by the host user; an administrator who rewrites the whole chain and rehashes every event can evade this consistency test. There is no independently anchored, immutable audit. Shared demo token is NOT verified identity. The app is localhost-only with synthetic records. Do not deploy reviewer publicly.

## Running
1. Extract ZIP to a fresh directory.
2. On Windows, double-click `RUN-JUDGE-LAB.cmd`. Requires Python >= 3.10.
3. Open `http://127.0.0.1:8766/lab` and use the one-session token printed in PowerShell.
4. Do not modify the independent `kiro_tasks/acceptance` tests. Actual Kiro IDE implementation/Hook/MCP evidence remains PENDING.

## Release/eligibility
This is a security-patched TEST BUILD, **not** a public GitHub release or an eligible/accepted Kiroween submission. Prior CoAi component inheritance must be disclosed. Devpost official status remains not submitted.
