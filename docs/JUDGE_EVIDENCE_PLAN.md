# CoAi — Judge evidence plan (2026-11-04)

## Claim levels
- `LOCAL_PASS`: repeatable tests in a sandbox; not Kiro, not cloud.
- `REAL_KIRO_PASS`: requires actual Kiro IDE/CLI execution evidence; currently PENDING.
- `PUBLIC_PASS`: public GitHub SHA / app URL verified independently; currently PENDING.

## Demonstration storyboard (under 3 minutes)
- 0:00–0:20: AI agent proposes closing synthetic DEMO-CARE-001 without a human authorization. The *intentionally unprotected synthetic baseline* changes the record; this is NOT a discovered security flaw in another product.
- 0:20–0:55: With CoAi, proposed exact contract has policy REQUIRE_APPROVAL and SHA-256 digest. Unapproved execution is blocked; changed digest and wrong reviewer credential are blocked.
- 0:55–1:30: In actual Kiro, show the spec task, Kiro-generated code diff, and actual Hook output. Do not use pre-recorded local tests as Kiro proof.
- 1:30–2:05: In actual Kiro MCP, propose the action; separately approve exact digest in local human review; MCP executes sandbox once with before/after versioned receipt. Replay fails.
- 2:05–2:35: Show audit verification, negative tests and public repo / deploy.
- 2:35–2:50: Honest limitations: synthetic database, shared-secret reviewer, local hash-chain not independently immutable; production roadmap includes OIDC RBAC and external notarization.

## Reproduction
1. `python -m unittest discover -s tests -v`
2. `python -m scripts.judge_before_after` (evidence is generated in the running environment, not a Kiro run)
3. For Kiro proof, open this folder, enable MCP and run actual calls; capture `KIRO_REAL_RUNTIME_GATE` with screenshot, request/response and date.

## GO/NO-GO
- Local synthetic firewall GO if all 81 tests and scripted negative scenarios pass.
- Kiro actual use NO-GO until actual execution and screenshot(s) exist.
- Public review NO-GO until repo source, license, `.kiro`, live app, video are independently accessible.
- Production trusted execution NO-GO until identity, secret handling, durable external attestation and independent security review.
