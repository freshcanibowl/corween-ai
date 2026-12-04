# Judge-ready CoAi PRD v1 (Proposed)

## Outcome
A judge can observe agent action denial, exact-action approval, one-time sandbox execution and tamper/replay rejection in one understandable end-to-end experience.

## Epic A — The story (P0)
**A1** A judge can load synthetic record DEMO-CARE-001 and see its current follow_up_status and version.
**A2** Agent submits exact action contract; its digest, policy verdict and action ID are visible.
**A3** Attempt to execute before approval returns explicit denial without changing record.
**A4** Reviewer sees field/old/new value, reason, version, digest, policy, and approves exact digest.
**A5** Execution revalidates approval and version, performs exactly one synthetic mutation and emits receipt.
**A6** Replay, modified digest, expired approval, invalid field and stale version are all denied with clear reason.

## Epic B — Judge UX (P0)
**B1** One homepage directs to live backend flows, not a disconnected static fake.
**B2** Timeline shows proposed/approved/executed without silently dropping invalid audit chain segments.
**B3 (Kiro-native PENDING)** Timeline kind filter: all/proposed/approved/executed, preserves action ID, accessible empty state; invalid filters rejected.
**B4** Clearly mark demo-token limitations and audit limitations.

## Epic C — Kiro proof (P0)
**C1** New development task linked from real Kiro Spec requirements/design/tasks.
**C2** Kiro save triggers configured PostFileSave hook and captures observable Kiro host trace.
**C3** Kiro calls actual CoAi MCP tool; saved tool request/result IDs, no passwords.
**C4** Before/after diff and UTC timestamps link the task to actual code and test changes.

## Epic D — Reproducible delivery (P0)
**D1** GitHub public repo: license, full source, `.kiro/` root, install and test, origin ledger.
**D2** Judge access at no cost through Jan 29 2027; a downloadable test build may be necessary if no hosted live backend URL is feasible.
**D3** English Devpost writeup and public YouTube <3 min with actual app and Kiro footage.

## Acceptance gate
All A1-A6 + B1-B4 + C1-C4 + D1-D3 independently verified or submission remains NO-GO. No synthetic proof counts as a Kiro run.
