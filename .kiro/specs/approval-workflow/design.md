# Design (initial, to be refined in Kiro)
Local Python stdlib package: `aaf.engine.DemoEngine` stores requests and events in RAM. `aaf.server` exposes loopback-only JSON HTTP endpoints. Audit event hash chain is an integrity demo, not a durable or trustworthy ledger. No MCP server or Kiro tool invoked at scaffold creation; the next phase adds a real Kiro agent-guided implementation and evidence.
