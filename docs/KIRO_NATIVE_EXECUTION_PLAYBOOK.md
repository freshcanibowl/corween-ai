# Kiro Native Proof: controlled execution playbook

**Status: NOT EXECUTED IN KIRO.** This document is a reproducible procedure and cannot attest native execution.

## Step 0: local setup (Windows PowerShell)

1. Extract this ZIP to a fresh Windows folder. Do **not** merge with the existing Git repository.
2. From the repo root run `py -3 -m unittest discover -s tests -q`.
3. Capture source baseline **before Kiro changes**: `py -3 scripts/native_evidence.py baseline`.
4. Run `powershell -ExecutionPolicy Bypass -File .\scripts\Prepare-Kiro-Native.ps1`.
5. Kiro workspace MCP config gets absolute `PYTHONPATH` and `COAI_TRUSTED_DB` pointing to local `.coai-local/`. The local state path and generated config are NOT evidence of Kiro invocation.
6. For local Reviewer in a separate PowerShell terminal, set `$env:COAI_TRUSTED_DB` to the displayed database, set `$env:COAI_DEMO_APPROVER_TOKEN` to a local-only test token, then run `py -3 -m aaf.reviewer`. Never expose it on the public Internet. Avoid placing the token in Git or terminal screenshots.

## Step 1: Kiro actual Spec → implementation

Open this workspace in Kiro IDE. Read `.kiro/specs/judge-managed-record-firewall/`. Request a **new** timeline kind filter on GET `/timeline`: exact `proposed`, `approved`, `executed`, or no filter. Unknown values must fail closed. Show an accessible empty state and preserve `action_id` and filter when navigating. Keep global hash-chain validation BEFORE filtering. Add automated tests. The initial version did NOT implement this filter.

Keep the actual Kiro session transcript or screen recording (sanitized). Write it to `.coai-local/native-proof/kiro_spec_session.txt` with real timestamps and Kiro actions. Do not generate this file as fake evidence.

## Step 2: Hook proof

`.kiro/hooks/run-tests.json` contains a candidate PostFileSave hook. While running actual Kiro, save a modified `aaf/*.py` file using Kiro and observe whether the hook fires. Export the real hook event and test process output to `.coai-local/native-proof/kiro_hook_output.txt`. A manually invoked unittest command is **not** hook proof.

## Step 3: MCP proof

In Kiro panel inspect MCP tool list for `coai-synthetic-readonly`, then call `coai_propose_record_change` with synthetic-only input. Reviewer and MCP must reference the same database. Record the actual tool name, structured response, request ID/time and whether the connection was successful in `.coai-local/native-proof/kiro_mcp_response.json`. No fictional tool responses. Execute only after explicit approval of exact hash; do not use production systems.

## Step 4: Independent reproducibility

Document the change, links to actual logs, and any limitations in `.coai-local/native-proof/kiro_development_notes.md`; have another developer reproduce. Run `py -3 scripts/native_evidence.py check`. **Even when all artifacts exist, status is MANUAL_REVIEW_REQUIRED, not PASS.** Source hash differences cannot authenticate a Kiro session.

## Gate decisions

- Local tests: PASS only if actually run.
- Kiro Spec-to-Code: PENDING until real Kiro changes and log independently reviewed.
- Kiro Hook: PENDING until actual automatic trigger log examined.
- Kiro MCP: PENDING until real Kiro tool response examined.
- GitHub Public Source: PENDING until remote API returns actual files and commit SHA.
- Online Demo: PENDING until a reachable site is verified.
- Devpost: NO-GO until all applicable requirements and real receipts meet official rules.

Do not include demo token, personal details, or internal file paths in public evidence.
