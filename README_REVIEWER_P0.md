# CoAi P0 Reviewer UI (Local Proof)

## What's added

- `python -m aaf.reviewer` — binds **127.0.0.1:8766 only** (not for public deployment).
- Read-only queue and detailed exact contract / digest view using shared SQLite.
- Explicit local password form approving exactly one pending action; execution must be a separate MCP tool call.
- Host and Origin guards, output escaping, strict form size, no token in JavaScript, GET URL or logs.
- `tests/test_reviewer_ui.py` — eleven regression/negative tests, all local tests now total 92.

See `docs/REVIEWER_LOCAL_RUNBOOK.md`. Test: `py -3 -m unittest discover -s tests -v`.

## Evidence integrity

The generated code was written and tested outside Kiro. Kiro Spec-to-Code, Hook and actual MCP tool usage all remain PENDING. Future Kiro changes must be real and supported by a tool log, code diff and replayable runtime receipt. Do not use this locally generated implementation as a claim that Kiro authored it.

## Security limitations

This is a synthetic local prototype. Approval shared token does not authenticate a human; audit hash chain is not immutable; the UI must never be exposed to the internet. Browser form posts token to loopback over plain HTTP; do not reuse production secrets. Public static GitHub Pages demo remains separate and does not approve these actions.
