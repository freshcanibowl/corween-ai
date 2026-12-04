# Judge reviewer UI — implemented locally, Kiro execution PENDING

- [x] Local-only review queue and exact contract/digest view (generated outside Kiro; not Kiro evidence).
- [x] Reviewer form with explicit confirmation, password field, Origin and Host checks.
- [x] Tests for failed token, tampered digest, cross-origin POST and HTML escaping.
- [ ] Open this project in the actual Kiro IDE and use Specs to **change or extend** the reviewer UI.
- [ ] Record genuine Kiro-generated code diff (not the original file creation).
- [ ] Trigger a real Kiro Hook and preserve its actual output.
- [ ] Use real Kiro MCP calls across the same SQLite path and capture request IDs/responses.
- [ ] Obtain independent reviewer test and public source commit SHA.

Suggested Kiro-generated improvement: add a review audit timeline and automated browser tests. Do not mark those tasks complete before Kiro implements them.

## P0 audit timeline continuation

- [x] Local timeline GET route with read-only global chain validation (created and verified outside Kiro, **not** native Kiro evidence).
- [x] Local HTTP tests for timeline, escaping, tamper suppression and no side effects (outside Kiro).
- [ ] **Kiro-native pending implementation:** add kind filter (`proposed`, `approved`, `executed`) to timeline with query preservation and empty state, following Spec → Code → Hook → MCP.
- [ ] Capture the actual Kiro-generated code diff, Hook event output, tool names and JSON responses.
- [ ] Independent reviewer to reproduce the new feature and store a recorded timestamp and SHA.
