# CorWeen AI — Build 01 Charter

## Product promise
**Before an AI agent changes a protected record, show the human the exact intended change; execute once only if an explicit, action-bound demo approval and policy allow it.**

## Entry strategy
- Hackathon: Kiroween 2026; proposed category **Frankenstein**.
- Eligible build must be newly created after **2026-10-30 09:00 PT**. Older code, templates, concepts and copied implementation need separate traceable disclosure. Project rename does not reset provenance.
- Product name: **CorWeen AI**. Prior identifier **CoAi** remains in source/provenance and existing GitHub repo until a validated repository migration is planned.
- Pre-existing source is not silently treated as hackathon-new; origin ledger remains a pending gate.

## End-to-end product slice (one high-risk action)
A sandbox agent requests to change `follow_up_status` on the synthetic record `DEMO-CARE-001`.

1. Reviewer sees proposed status, expected record version, exact digest, risk and policy.
2. Execute-before-approval is refused.
3. Local reviewer explicitly approves the precise action digest.
4. Separate execution verifies approval, policy, version, expiry and nonce.
5. Exactly one synthetic update succeeds; replay, alteration and stale-version attempts fail.
6. Read-only Audit Timeline verifies the full global chain before displaying events.

**Excluded from submission claims:** real patient/pet care outcomes, verified approver identity, production security, cryptographically immutable audit, real-world external tool effects.

## Real Kiro contribution (NOT DONE YET)
Use Kiro IDE to implement the missing Timeline Event Filter: all/proposed/approved/executed, invalid-value refusal, preserved navigation, no-result state, full-chain verification and negative tests. Capture actual Spec-to-Code diff, PostFileSave automatic Hook transcript, and invocation of `coai_verify_record_audit` inside Kiro MCP.

## Why Continue / Stop Criteria
| Why Continue | Stop/Kill Criterion |
|---|---|
| Strong focused sandbox proof | No traceable new-project eligibility by final review |
| Fits Frankenstein integration theme | Cannot produce genuine Kiro implementation evidence |
| Reproducible security negative tests | Cannot provide accessible working demo and source |
| Potential reusable developer execution control | Demo would require false claims of identity or production safety |

## Judge deliverables
Root `.kiro/`, LICENSE, full GitHub source, clean local test procedure, judge-accessible application URL or downloadable test build, publicly visible YouTube demo under 3 minutes, English Kiro usage write-up, official Devpost submission receipt. **Current overall gate: NO-GO.**

## Source references
- https://kiroween.devpost.com/rules
- https://kiroween.devpost.com/resources
- https://kiro.dev/docs
