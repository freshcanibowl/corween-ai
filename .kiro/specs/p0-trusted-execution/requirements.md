# P0 Trusted Execution — Requirements

**Status:** Implementation independently authored and unit tested. Kiro IDE run PENDING.

1. An MCP client may propose a synthetic `sandbox.record_observation` action with a canonical JSON contract and SHA-256 digest.
2. MCP clients cannot approve. Only a human operating a **loopback HTTP** gate may approve the **exact** digest with a local demo capability token.
3. Absent, mismatched or expired approval blocks execution; denied, repeated or mutated contracts never execute.
4. Successful execution writes a sandbox receipt only (`external_effect=false`) to SQLite; the operation has no network side effects.
5. MCP and HTTP processes share a local SQLite database, eliminating split-brain between those two paths.
6. Append-only-by-application event hashes can be verified; administrator tampering remains possible; never call this immutable audit.
7. Legacy public GitHub Pages remains a **separate browser simulation**; this P0 slice is **not** publicly deployed.
8. Kiro specs, hooks and MCP actual execution require screenshots/logs from user Kiro installation, not fabricated receipts.
