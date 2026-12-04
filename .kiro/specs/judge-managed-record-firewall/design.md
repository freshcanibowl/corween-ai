# Design

Existing implemented slice: `aaf/managed_record.py`, `aaf/mcp_server.py` tools `coai_propose_record_change`, `coai_execute_record_change`, `coai_get_record_change`, `coai_verify_record_audit`, and `aaf/server.py` localhost approval API. Separate processes share `COAI_TRUSTED_DB` SQLite; SQLite transactions serialize execution. No external data or effects.

## Kiro task awaiting real IDE session
Build a *new* localhost-only reviewer view that shows pending synthetic managed-record actions and displays the exact contract hash, target field, before/after values, policy reason, and explicit external-effect disclaimer. Preserve all existing tests. Add UI acceptance tests. Store the actual Kiro implementation diff and Hook logs after running them; do not prefill outcomes.
