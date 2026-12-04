# CoAi Build 05 runbook (Windows)
1. Unzip into a **new** directory; do not overwrite an existing checkout.
2. `Set-Location .\coai-kiroween-2026`
3. `& .\scripts\Build05-Verify.ps1` (requires `py -3`).
4. Open this directory in Kiro IDE and inspect `.kiro/settings/mcp.json`.
5. If `python` is not on PATH, update `command` to your local interpreter executable only (no secrets). Avoid putting a personal absolute path in public Git.
6. Ask Kiro to list the MCP tools from `coai-synthetic-readonly` and invoke `coai_preview_care_action` using `pet=Pika`, `observation=Synthetic demo: ate half meal`.
7. Confirm result shows `external_effect: false` and record screenshots/transcript + actual environment/versions in `evidence/`.
8. Do a separate real Kiro spec-led change and Hook run; existing disabled Hook is NOT evidence.
9. Do not connect any production DB, medical records, real reminder service, or customer data.

**Limitations:** MCP server is isolated from web app state and is read-only. It is not a real reminder service or authentication layer. `initialized` and cancellation notifications are accepted without response. A single-client stdio integration smoke was tested; full Kiro compatibility is not verified.
