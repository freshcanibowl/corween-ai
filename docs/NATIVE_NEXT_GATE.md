# Kiro native next gate — evidence before claims

## Current evidence

* 107 earlier Python tests + 3 new local probe tests are run outside Kiro. These are **not** Kiro IDE evidence.
* `scripts/kiro_local_mcp_probe.py` spawns a real stdio MCP subprocess with a disposable database. Successful responses prove local protocol readiness only.
* `.kiro/hooks/run-tests.json` uses `.*\.py$` to match Python saves without assuming POSIX-only workspace-relative paths. This is a configuration improvement, not proof of the hook actually firing.

## Windows execution

From the project root run `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Native-Preflight.ps1`.
The script: runs tests, launches disposable MCP subprocess, preserves any existing source baseline, and prepares the workspace MCP config for Python and a local SQLite database. It intentionally produces `KIRO_*_GATE=PENDING`.

## Actual Kiro steps (must be observed)

1. Open this extracted project root in the Kiro IDE; open Kiro panel -> MCP Servers and verify `coai-synthetic-readonly` connects. Record version and timestamp.
2. Open `.kiro/specs/judge-managed-record-firewall` and ask Kiro to implement **the not-yet-implemented event-kind filter** in `aaf/reviewer.py` (proposed/approved/executed, invalid filters rejected, empty result state, global integrity validation before filtering). Require real tests.
3. Save Python implementation from inside Kiro; check Hooks for the actual PostFileSave command event. Capture exact event and output. Merely running tests manually is not enough.
4. In Kiro chat call `coai_verify_record_audit`, then `coai_propose_record_change` with **synthetic-only** record, and save the returned JSON and timestamp. If the synthetic record is missing, first seed the local fixture according to the project runbook; do not invent a successful proposal.
5. Before any screenshot export, remove reviewer token and personal absolute paths. Save unedited raw evidence locally in `.coai-local/native-proof/` and separately create sanitized copies for publication.
6. Run `py -3 scripts/native_evidence.py check`; even with all artifacts it only returns `MANUAL_REVIEW_REQUIRED`.

## Verification limitation

Local execution does not authenticate Kiro agent identity, Hook origin or recorded tool calls. No GitHub Push or Devpost submission is implied by this package.
