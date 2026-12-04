# MVP PRD — Build 01
**Problem:** Agent tools can produce proposed actions without clear user authorization or reviewable receipts.
**Audience:** Technical operator reviewing synthetic pet-care workflow actions.
**Goal:** One working, local, synthetic end-to-end request → owner approval/rejection → mock reminder → audit verification.
**Out of scope:** Real veterinary advice, actual IoT, personal health records, payments, production auth, multi-tenancy, real MCP, production deployment.

## User stories
- As a demo operator I can submit a synthetic pet observation and see a pending approval.
- As a demo owner I can approve or reject a suggested action.
- As an auditor I can verify whether the in-memory event chain was altered.

## Acceptance
- Inappropriate/missing values rejected; unauthorized synthetic actor blocked.
- Repeated approvals and approvals after rejection denied.
- Tool result explicitly states `external_effect=false`.
- Tamper in one event is detected when checking the chain.
- All tests run offline using Python stdlib.

## V1 next steps (not built in Build 01)
Secure identity / session credentials; durable database; real MCP tool adapter; safe tool allowlist; task queues; UI; meaningful Kiro-generated specs and actual hooks; production-grade audit/monitoring. All extensions require separate acceptance evidence.
