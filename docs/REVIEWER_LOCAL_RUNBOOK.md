# Human Approval Reviewer UI — localhost proof only

This is an operator-facing, **local-only** approval page for synthetic managed-record changes.
It uses `COAI_DEMO_APPROVER_TOKEN` as a demo shared secret. It **does not authenticate a real person**.
No production or external integrations are made. There is no publicly deployed reviewer, no TLS,
no real RBAC, no SSO and no production authorization certification.

## Run on Windows — two terminals

From the project root in PowerShell:

```powershell
$env:COAI_TRUSTED_DB = "$PWD\.coai-local\review.sqlite3"
$env:COAI_DEMO_APPROVER_TOKEN = Read-Host 'Set a local DEMO token (not a production secret)'
py -3 -m aaf.reviewer
```

Open `http://127.0.0.1:8766/` in the browser. It only listens on loopback.
The demo token is submitted using an HTML password form directly to localhost. It is **not** in the frontend source,
JavaScript, a URL, or logs. HTTPS is not provided; do **not** access remotely or reuse important passwords.

In a separate terminal, use the **same** database path:

```powershell
$env:COAI_TRUSTED_DB = "$(Get-Location)\.coai-local\review.sqlite3"
py -3 -m aaf.mcp_server
```

Kiro must run a genuine MCP tool call (not merely paste tool name). Ask for
`coai_propose_record_change` with `record_id=DEMO-CARE-001`, `field=follow_up_status`,
`new_value=scheduled`, `expected_version=1` and a synthetic reason. Refresh reviewer URL,
inspect contract and digest, type the same demo token and `APPROVE EXACT ACTION`.
Then in Kiro call `coai_execute_record_change` with the actual action ID and contract hash.

**Important**: The reviewer process and MCP process must share the same `COAI_TRUSTED_DB`.
An MCP server started by Kiro must be configured with the same DB environment variable.
Do not claim an actual Kiro call until the tool's real response and evidence exist.

## Reproducible local tests

```powershell
py -3 -m unittest discover -s tests -v
```

The local tests use synthetic data. Missing Kiro / GitHub / YouTube / Devpost evidence remains PENDING.
