# Judge-facing spec: Managed Record Firewall (synthetic)

## Scope
An autonomous agent wants to set the follow-up status of synthetic record DEMO-CARE-001. The action is high-risk. A human review step binds authorization to an exact action hash. The sandbox must deny pre-approval execution, hash changes, stale versions and replay.

## Acceptance criteria
1. Policy decisions are DENY or REQUIRE_APPROVAL, with precise reasons.
2. Only the allowed record, field and status values may be proposed.
3. Approver must approve exact contract_hash; a mismatched hash fails closed.
4. Execution checks expiry, hash, allowed tool and current record version again.
5. A successful sandbox execution increments version once and stores a receipt.
6. Duplicate or concurrent executions do not create a second update.
7. The reviewer UI must show the contract hash and reason, and distinguish synthetic from live mode.
8. Automated negative tests, plus a recorded Kiro Hook run, must demonstrate the claims.

## Truthfulness
Local demo only. Shared-secret approval is NOT real human authentication; hash-chained SQLite is NOT immutable evidence. Never claim Kiro generated code unless it actually does.
