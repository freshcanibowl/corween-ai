# Design
- Transport: stdio (one JSON-RPC 2.0 message per input/output line).
- Tools: `coai_preview_care_action`, `coai_verify_demo_audit`.
- Engine is isolated synthetic memory, not the running web application's state.
- Approval and execution remain in the local web DemoEngine; MCP never bypasses approval.
- No authentication: NOT for network deployment or real users.
