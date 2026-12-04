# CoAi Build 04 — Local Agent Studio

## Scope
Local-only synthetic application. No real pet, clinical, financial, or production data. No cloud deployment. This version does not implement login, actual MCP, durable evidence, or deployed Kiro integration.

## Start on Windows (PowerShell)

```powershell
Set-Location "$env:USERPROFILE\Downloads\CoAi_Build04_Run\coai-kiroween-2026"
& .\scripts\Build04-Verify.ps1
py -3 -m aaf.server
```

Visit http://127.0.0.1:8765/ (localhost only).

## Demo
1. Enter synthetic owner/pet/observation.
2. Create action request.
3. See proposed action, approve or reject.
4. Observe simulated tool result (no real-world effect).
5. Verify audit chain and inspect event timeline.

## Known limitations
- Approval `actor` is supplied by the browser: not real identity verification.
- Hash chain is in-memory and disappears on restart; not a tamper-proof ledger.
- Request state is not persisted.
- Frontend only exposes latest request until refresh.
- Kiro runtime and Hooks execution remain unverified.
- Do not bind to external network interfaces or deploy this server publicly.
