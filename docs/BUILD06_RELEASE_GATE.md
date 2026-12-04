# CoAi Build 06 — Release and Kiro Evidence Gate

Status: LOCAL PREPARED; **KIRO REAL RUNTIME PENDING**; GITHUB PENDING; DEPLOY PENDING; DEVPOST PENDING.

## Scope
- New independent repo; preserve old repositories unchanged.
- Synthetic-only demo, no production data or real side effects.
- The existing `aaf` module is retained for compatibility; CoAi is the public brand.

## Critical distinction
The included `aaf.mcp_server` uses line-delimited JSON-RPC over stdio. Actual Kiro MCP compatibility has not been confirmed. If Kiro reports handshake or framing errors, capture logs and repair transport before claiming the MCP gate passed. A successful offline JSON-RPC test **does not** establish full MCP interoperability.

## Kiro runtime acceptance (manual)
1. Open the project root in Kiro IDE. Confirm `coai-synthetic-readonly` connects.
2. Ask Kiro to list tools and call `coai_preview_care_action` with synthetic inputs.
3. Ask Kiro to call `coai_verify_demo_audit` and copy unedited tool output.
4. Use Kiro Specs for an actual edit; record changes to specific files and commit hash.
5. Configure a Kiro Hook using the installed Kiro version, deliberately trigger it via an agent file write, and preserve original log. The existing disabled hook JSON is a **candidate**, not proof of execution.
6. Fill in `evidence/KIRO_RUNTIME_RECEIPT_TEMPLATE.md` and mark only evidence-backed items PASS.

## Public GitHub release gate
- Verify `git status`, branch, commit SHA, creation dates and new work boundary.
- Public repository root must include `/.kiro`, license, source, tests, docs and reproducible run instructions.
- Scan for secrets and user records; review license implications and upstream provenance.
- Verify public GitHub URL externally, demo access without prod credentials, demo video <3 minutes.
- Disclose pre-existing work truthfully in Devpost, including reused code.

## NO-GO blocking conditions
- Any real customer or healthcare data, credentials, production endpoints, or unauthorized execution.
- Missing real Kiro use evidence, broken independent demo, missing license/.kiro, missing GitHub URL or missing YouTube video.
- Eligibility not personally confirmed.
