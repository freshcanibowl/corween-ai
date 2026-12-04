# Genuine Kiro Task — CorWeen AI Build 03 (do this inside Kiro)

You are in the **CorWeen AI** competition project. Read `AGENTS.md`, `.kiro/specs/corween-ai-native-sprint/{requirements,design,tasks}.md`, and `kiro_tasks/README.md`. Do not modify other projects.

Implement the pending **Audit Timeline Event Filter** using actual Kiro code changes. Do not edit the independent tests in `kiro_tasks/acceptance/` merely to obtain PASS. The standard suite already passes; the new acceptance suite is intentionally failing before you implement functionality.

1. Add strict event kind allowlist: all/absent, proposed, approved, executed. Unknown/duplicate query params return HTTP 400. Preserve action_id and selected filter in rendered links/forms.
2. Always validate the entire SQLite audit chain before filtering; return HTTP 409 if any event is tampered, even if it belongs to another action. Keep rendering HTML escaped and UI read-only.
3. Display an accessible 'No matching events' state when filtered result is empty.
4. Write new tests under `tests/` for filters, tamper, invalid input, empty results. Keep backwards compatibility and do not introduce new external side effects.
5. Confirm standard tests and `kiro_tasks/acceptance` are GREEN.
6. Enable and show an **actual Kiro PostFileSave Hook** automatic trigger (not just manual script execution). Save its genuine output.
7. Invoke `coai_verify_record_audit` through the **actual configured Kiro MCP client** and preserve actual tool response; a direct Python MCP subprocess test cannot satisfy this item.
8. Provide Kiro session extract/screenshots and the actual modified source diff, with any local secrets and personal paths redacted before publication.

Never claim a native Kiro gate as PASS from fake or locally synthesized receipts. Do not modify the provenance ledger to invent creation dates. The reviewer is localhost and demo-token-only, not production human auth.
