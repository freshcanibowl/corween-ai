# Genuine Kiro Tasks — PENDING

- [ ] K1 Read project charter, previous implementation and these specs inside Kiro.
- [ ] K2 Implement audit timeline event filter and accessible UI through Kiro, modify code and tests.
- [ ] K3 Show genuine before/after diff attributable to Kiro session.
- [ ] K4 Demonstrate real PostFileSave Hook auto-trigger and record original log.
- [ ] K5 Invoke `coai_verify_record_audit` from connected Kiro MCP client; record original tool response.
- [ ] K6 Pass full regression, maintain sandbox boundaries.
- [ ] K7 Human review evidence, redact machine paths/secrets and only then update status.

Do not check any box based on scaffolding or local CLI-only tests.

## Build 03 — independent red/green acceptance
- [ ] K8 In genuine Kiro, inspect `kiro_tasks/acceptance/test_timeline_filter_acceptance.py`; initial contract is RED. Do not modify independent acceptance tests to force PASS.
- [ ] K9 Implement R1–R6, add tests under `tests/`, demonstrate baseline GREEN + acceptance GREEN.
- [ ] K10 Preserve actual Kiro evidence, review provenance, publish full sanitized repository only after legal and technical gates.
