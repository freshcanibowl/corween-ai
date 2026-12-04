# Kiro Native Evidence — independently reproducible gate

**All entries are PENDING until run in actual Kiro. Local tests cannot mark these PASS.**

## Task intentionally not implemented in the distributed source

1. Open the project root in Kiro IDE. Inspect `.kiro/specs/judge-managed-record-firewall/`.
2. Have Kiro implement a **kind filter** on the read-only `/timeline` route, accepting only `proposed`, `approved`, `executed` (and empty == all). Reject unknown values. Add useful empty-state UI.
3. Record real generated changes: `git diff -- aaf/managed_record.py aaf/reviewer.py tests/` before committing.
4. Prove real PostFileSave Hook triggered during source save. Capture date/time, raw Hook log, invocation and exit code. Running unittest manually is NOT a Hook receipt.
5. In Kiro Chat, list MCP tools from `coai-synthetic-readonly` and call `coai_propose_managed_record_update`. Use a **synthetic** record and confirm real tool response IDs. Follow the existing MCP instructions in the project; the tool name can vary; do not invent results.
6. Execute the *separate* local reviewer and inspect event history. Share same COAI_TRUSTED_DB env path in Kiro MCP and reviewer. Kiro MCP configuration may need environment adaptation on Windows. Avoid production credentials.
7. Have another person independently follow README and capture reproducible logs.

## Evidence recording (fill only after real observation)

| Gate | Status | Raw evidence location | Independent verifier |
| --- | --- | --- | --- |
| Kiro Spec to Code | PENDING | — | — |
| Actual Kiro Hook auto trigger | PENDING | — | — |
| Actual Kiro MCP tool call | PENDING | — | — |
| Public repo commit SHA | PENDING | — | — |
| Public demo | PENDING | — | — |

Do not upload raw tokens, sensitive file paths, personal data, or secrets to GitHub/Devpost. Reviewer shared-token auth is illustrative only; not production identity verification. A SQLite SHA chain is not externally immutable.
