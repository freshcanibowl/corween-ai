# CoAi — Human-Controlled Execution Firewall (Frankenstein)

**Scope status:** Proposed, not a Devpost-submitted PRD or validated user demand.

## One sentence
When an AI agent proposes a high-risk record change, CoAi refuses direct execution until an authorized decision approves **that exact action**, then executes at most once in a purely synthetic sandbox and leaves a reviewable audit trail.

## First target user
Developers implementing AI agents with write tools; this is a usability hypothesis to validate, not measured traction.

## The one demonstration
1. Show intentionally unprotected local mock accepting `sandbox.update_managed_record` on a fake record.
2. Propose the same action through CoAi; policy requires approval and execution is denied beforehand.
3. Show action digest, before/after values, reason, expiry and expected version in reviewer.
4. Approve exact digest with demo-only token; explicitly disclose no production-grade identity verification.
5. Execute once; repeat fails, tampering fails; audit timeline shows ordered events.

## Product boundary
IN: Existing Python engine, MCP, localhost reviewer, one synthetic field, replay/tamper/expiry guards, original evidence, official compliance, real Kiro authored timeline filter.
OUT: payment, patients, real veterinary data, production IAM/SSO, cloud agent autonomy, blockchain/immutable ledger, multi-product integration, unverifiable claims about identity.

## Explicit constraints
- No changes to CAIOS, CARLi, PAIR, CaniBowl, CaniPay or EvidenceKit repositories.
- Kiro should implement the **still-pending filter**; do not implement the filter outside Kiro and then present it as Kiro-developed.
- Browser-only demo is labeled simulation unless connected to the real server and tested end-to-end.
- Evaluation needs independent fresh checkout, setup instructions, and test credentials confined to synthetic mode.

## Stop / Kill
If authentic Kiro contribution, originality documentation, public reviewer-accessible app or video cannot be obtained before deadline: NO-GO for submission. Continue independent product research only on separate track.
