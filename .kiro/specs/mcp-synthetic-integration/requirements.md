# Build 05 MCP Requirements
1. MCP server MUST run via stdio JSON-RPC and never print human logs to stdout.
2. `initialize`, `ping`, `tools/list` and `tools/call` MUST work.
3. All tools MUST use synthetic data; all tools MUST be read-only and have `external_effect=false` where applicable.
4. Invalid requests and unknown tool calls MUST fail safely.
5. No production endpoints, data stores, or API credentials are permitted.
6. Kiro actual integration proof is PENDING until recorded from a real Kiro session.
