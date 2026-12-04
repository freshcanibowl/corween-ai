# P0 Trusted Execution — Design

Agent/Kiro MCP stdio `coai_propose_trusted_action` -> SQLite canonical Action Contract (`tool`, `args`, `risk`, `version`) -> HTTP `POST /trusted/actions/{id}/approve` (loopback, exact SHA256 + explicit demo token) -> MCP `coai_execute_approved_action` -> transactional SQLite one-time `effects` insert + receipt -> `coai_verify_trusted_audit`.

All actions require explicit approval, irrespective of risk (conservative fail-closed policy). Connection to real tools, OAuth, IAM, durable external audit anchoring, and public API authentication are deliberately excluded. Application code uses SQLite BEGIN IMMEDIATE to serialize concurrent execution. JSON is canonicalized with sorted keys and compact separators; request hash does not include random UUID.

**Threat model limitations:** local demo token is a shared secret, not named human identity. Anyone controlling DB files or process can alter data and recalculate the hash chain. Never publish this HTTP server or commit the SQLite file or token. MCP can trigger a pre-approved sandbox action; no external effect exists.
