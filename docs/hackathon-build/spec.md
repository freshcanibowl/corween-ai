# CoAi Technical Implementation Spec — Judging Slice

## Source of truth
Re-use the present repository's `aaf/managed_record.py`, `aaf/mcp_server.py`, `aaf/reviewer.py`, `aaf/server.py`, `tests/` and `.kiro/`; **do not rebuild** trusted execution or migrate to external data.

## Architecture
`Agent / Kiro MCP` -> `action contract` -> `policy` -> `Reviewer UI (127.0.0.1 only)` -> `approval binding` -> `execution gateway` -> `SQLite synthetic record` -> `receipt / global audit chain` -> `timeline`.

The frontend must never hold a hard-coded approval secret. Existing demo token is not cryptographic identity. SQLite hash-chaining is local tamper detection, not externally immutable anchoring. `COAI_TRUSTED_DB` must resolve to the same absolute file for every local process.

## Files and responsibilities
- `aaf/managed_record.py`: canonical contract, policy, expiry, exact digest, conditional single-write execution, audit.
- `aaf/mcp_server.py`: local JSON-RPC MCP tools, stdio; no external writable integrations.
- `aaf/reviewer.py`: local review queue and timeline; **Kiro-generated target for B3**.
- `aaf/server.py`: existing localhost API; preserve its security boundaries.
- `.kiro/specs/official-kiroween-compliance/`: the target new Kiro task for filtered timeline with real Kiro diff.
- `.kiro/steering/`: enforce no production effects, no fake provenance, use original tests.
- `.kiro/hooks/run-tests.json`: configuration; **hook automation must be observed in Kiro**.
- `scripts/native_evidence.py`: compare before/after; cannot certify Kiro authorship.
- `docs/hackathon-build/origin-ledger.csv`: list file groups and evidence of their creation and sources.

## B3 Kiro-native change contract
Inputs: optional `kind` query with values `all|proposed|approved|executed`. Invalid values return 400. Audit chain verification occurs **before filtering**, and invalid chain fails closed with 409. HTML escaped, selected action and kind retained, `aria-live` empty state when no events match. No write operations performed by GET.

Acceptance: real code diff plus 5+ new tests (allowed values, invalid, empty, tamper, HTML escaping), observed Kiro hook, observed Kiro MCP call, sanitized evidence. Existing 120 tests must remain green after Kiro changes.

## Reproduction
Fresh clone -> Python 3.10+ -> `python -m unittest discover -s tests -q` -> run localhost server/reviewer -> synthetic before/after scenario -> inspect audit -> attempted replay denied. This is a requirement, not yet verified on a public clone.

## References
- https://kiro.dev/docs/guides/
- https://kiro.dev/docs
- https://kiroween.devpost.com/rules
