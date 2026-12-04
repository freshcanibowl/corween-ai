# Requirements — Kiro-native Timeline Filter

**NOT YET IMPLEMENTED BY KIRO.** Target Kiro IDE work for Kiroween 2026; do not tick until host evidence exists.

1. GET timeline supports `kind=all|proposed|approved|executed`, case-sensitive, default all.
2. Unsupported values return HTTP 400, not a fallback to all.
3. Verify the complete global audit hash chain before filtering; on corruption return 409.
4. Preserve action ID and selected kind in navigation.
5. Empty result has accessible message; HTML and event text escaped.
6. Reading filtered timeline cannot write to protected record or approvals.
7. Add direct HTTP and tampering tests; existing 120 tests remain green.
8. Save actual Kiro Spec, generated code diff, PostFileSave observation, MCP tool output; review evidence independent of local CLI.
