# Development notes — Timeline kind filter (Kiro native sprint)

## What changed
One file, one branch: `aaf/reviewer.py`, `ReviewerHandler.do_GET`, `/timeline`.

1. Query parsing now uses `parse_qs(u.query, keep_blank_values=True)`.
   Rationale: `parse_qs` drops blank values by default, so `kind=` would be
   indistinguishable from no filter. The contract requires an explicit empty
   value to be a 400, so blank values must survive parsing to be rejected.
   This does not alter `action_id` handling (empty `action_id` was already
   and remains a 400).

2. `kind` parameter validation (before the audit call):
   - Present more than once (`kind=approved&kind=executed`) → 400
     "Duplicate kind parameter; only one filter value is allowed".
   - Value not in `('proposed','approved','executed')` (includes empty
     string, SQL payloads, anything else) → 400
     "Invalid kind filter; must be proposed, approved, or executed".

3. Integrity gate order is unchanged and runs for every request:
   `firewall.audit_timeline(aid)` → `GateError` → 404;
   `chain_valid` false → 409. Only after this do we select
   `events = [ev for ev in events if ev['kind'] == kind]`, so no kind value
   (or any query parameter) can bypass the global hash-chain check. The
   acceptance tamper test (valid `kind=proposed`, tampered ledger) confirms
   the 409 still fires.

4. Rendering:
   - Filter navigation is always present:
     `kind=proposed | kind=approved | kind=executed | all` links, each
     carrying the action_id. With a filter selected the page shows
     "Filter: <kind>", so the selected `kind=<value>` link is preserved.
   - Empty filtered result renders
     "No matching events for this filter." plus a "View all events" link.
     The accessible phrase 'no matching events' is present
     case-insensitively (test lowercases the body).
   - Without `kind`, behavior is identical to before: all events, all
     previous markup.

## Decisions and trade-offs
- kind syntax validated (400) before the ledger call, event *selection*
  after it. The contract only requires that a valid kind cannot bypass the
  chain check; an invalid kind short-circuits to 400 without touching the
  ledger, which also avoids issuing audit reads for malformed queries.
- An empty list after filtering shows the message rather than a bare `<ol>`;
  the "all" link guarantees recovery navigation.
- The nav is shown on unfiltered pages too: harmless for the default test
  (it only asserts presence of both event kinds) and keeps the UI
  consistent.

## Verification
- Acceptance: `py -3 -m unittest discover -s kiro_tasks/acceptance -p "test_*.py" -v`
  → 8/8 PASS (was 2/8).
- Regression: `py -3 -X utf8 -m unittest discover -s tests -q`
  → Ran 158 tests, OK (skipped=1). BUILD07_MCP_SUBPROCESS_GATE=PASS.
- Offline hook runner: COAI_HOOK_LOCAL_TEST=PASS (158 tests, exit 0).
- MCP stdio probe: LOCAL_MCP_SUBPROCESS_PASS.

## Known issues (pre-existing, unrelated to this patch)
- `tests/test_release_handoff.py` fails under the Windows cp1252 default
  encoding (UnicodeEncodeError writing a file containing U+2192) —
  reproduces identically on the untouched pristine copy; runs green under
  `-X utf8` / PYTHONUTF8=1. Fix candidate (out of scope here): pass
  `encoding='utf-8'` to `write_text` in that test.
- The PostFileSave hook candidate remains disabled in the IDE; the hook
  output in evidence/ is the offline manual invocation, provenance
  unverified by design.
- KIRO_IDE_GATE=PENDING: no in-IDE hook/MCP invocation has been recorded.

## Tests
The acceptance contract in kiro_tasks/acceptance was read and executed as-is.
No test file was modified.
