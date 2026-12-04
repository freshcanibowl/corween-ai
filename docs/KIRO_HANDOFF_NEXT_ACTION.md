# CoAi Kiro Native Evidence / Release Handoff (P0)

## What is proven
- Local Python unit, HTTP, SQLite, MCP subprocess, audit and reviewer tests passed in the packaging environment.
- Kiro MCP config and PostFileSave hook are present in the workspace.

## What is not proven
- No verified Kiro IDE/CLI Spec-to-Code execution or Kiro-triggered Hook/real MCP response.
- No remotely verified public source, Pages, video or Devpost submission.
- Human approval still uses a shared local demo token, not verified human identity.

## One-time on Windows
1. Extract project to a NEW folder. `py -3 -m unittest discover -s tests -q`.
2. `py -3 scripts/native_evidence.py baseline` **before** Kiro edits. Do not overwrite baseline.
3. `.\scripts\Prepare-Kiro-Native.ps1` using Windows PowerShell, then inspect the generated config and start Kiro with the project root open.
4. In Kiro, **genuinely implement** the pending event-kind filter in `aaf/reviewer.py`, add tests, and save with the agent to trigger PostFileSave. Capture IDE hook view and session logs; an independently run Hook script is not valid provenance.
5. From Kiro, explicitly invoke `coai_verify_record_audit` and capture response. Before claiming approval workflow, demonstrate the proposal and execution tools connected to the SAME SQLite file.
6. Review changes: `py -3 scripts/native_evidence.py check`; MANUAL_REVIEW_REQUIRED means documents appear complete, not Kiro verified.
7. **Before GitHub publication**, run `.\scripts\Restore-Public-MCP.ps1`, then `py -3 scripts/kiro_release_snapshot.py`, then review `git diff --cached` and `git status --short`; do not publish `.coai-local` or secret keys.

## Exact source of evidence
- LOCAL: unit/integration tests and subprocess probes.
- KIRO NATIVE: IDE session, actual code diff, Kiro Hook logs, MCP tool invocations and response (currently pending).
- REMOTE: GitHub commit and Pages URL actually reachable by a separate reviewer (currently pending).

## Fail-closed release policy
Public release readiness means READY_FOR_MANUAL_REVIEW, not 'safe to push'. Verify copyright, eligibility, privacy, secrets, git history, and exact staged file list before manually publishing. Never auto-approve execution tools in MCP.
