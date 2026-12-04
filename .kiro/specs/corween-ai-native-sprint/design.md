# CorWeen AI Native Sprint — Design

Use existing `aaf/reviewer.py` route and existing `aaf/managed_record.py` audit-chain verifier. Do not create a new execution engine. Keep strict allowlist for query `kind`; validate the global chain before filtering. Keep `action_id` scoped in navigation. Use accessible semantic markup and HTML escaping. Do not expose demo approval token in JS or checked-in files. New tests should live under `tests/`.

No production integrations. Existing MCP tool names remain `coai_*` for backward compatibility. Do not modify the native-evidence baseline after Kiro changes.
