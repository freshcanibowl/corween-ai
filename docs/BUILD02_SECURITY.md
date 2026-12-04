# Build 02 Threat Model and Boundaries

## Verified in local test suite
- Single-process mutex serializes state changes; repeated approvals blocked.
- Owner-supplied idempotency key deduplicates create requests, rejects payload conflict.
- Mock tool has no external effects; failure marks `tool_failed` and blocks replay.
- SHA-256 event hash chain detects edits relative to current in-memory head.
- Generated state-transition cases complement fixed unit tests (not Hypothesis PBT).

## Explicit limitations / production NO-GO
- `actor` is provided by caller: **NOT AUTHENTICATION**. No real RBAC.
- In-memory state, key index and audit head vanish after restart.
- No external trust anchor, signatures, durable append-only storage or safe distributed concurrency.
- `MockReminderTool` is not a remote MCP server or genuine MCP protocol integration.
- No browser UI or deployed working demo yet.
- No actual Kiro Agent/Hook execution has been verified.
- Do not expose demo port, use real customer data, attach production credentials, or claim regulatory compliance.

## Next production-readiness priorities
Authenticated session, explicit owner grants, transactional persistent outbox, durable audit append, independent audit verification, input limits, threat-model review and observability.
