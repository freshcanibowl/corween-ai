# Build 03 local red/green receipt (13 Nov 2026)

- Original baseline regression suite: **128 tests, PASS**. Generated in this local execution environment; not the user's Windows machine or Kiro.
- Independent feature acceptance: **8 tests executed, 2 passed, 6 failed**, expected because event-kind filtering is intentionally NOT implemented yet.
- Exact execution: `python -m unittest discover -s kiro_tasks/acceptance -p "test_*.py" -v`.
- Failed checks: approved filter excludes proposed, executed filter excludes earlier events, no-match accessible message, `kind` parameter preserved in navigation, invalid `kind` rejected, duplicate `kind` rejected.
- Existing checks that pass: no filter still displays all events, invalid global chain blocks even with a filter.
- This receipt is a **local pre-Kiro** fixture record, not proof of Kiro Spec-to-Code, Hook or MCP.
- Kiro native tasks remain PENDING. Never mark them PASS based on these scripts, documents, or local subprocess probes.
