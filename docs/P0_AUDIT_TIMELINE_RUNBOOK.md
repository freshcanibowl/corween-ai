# CoAi P0 Local Approval Audit Timeline — Build continuation

## Implemented locally (not Kiro-generated)

- `GET /timeline?action_id=...` displays proposed/approved/executed event records from `managed_events`.
- The *complete* global SQLite event chain is checked before filtering events for one action.
- Invalid hash linkage causes HTTP 409 and **does not display a partial timeline as valid**.
- HTML is escaped and the reviewer token never appears in timeline output.
- No writes take place when viewing the timeline.

## Reproduce on Windows (project root)

```powershell
py -3 -m unittest discover -s tests -v
$env:COAI_TRUSTED_DB = "$PWD\.coai-local\review.sqlite3"
$env:COAI_DEMO_APPROVER_TOKEN = Read-Host "Set a LOCAL demo token"
py -3 -m aaf.reviewer
```

Visit http://127.0.0.1:8766/ and select an action then **View approval audit timeline**. The MCP server needs the same `COAI_TRUSTED_DB` environment value to share the state. No service is exposed publicly. Never use real records or credentials.

## Kiro actual-runtime proof — PENDING

To obtain genuine Kiro evidence, open THIS folder in Kiro IDE and ask Kiro to implement a new *not yet implemented* enhancement: search/filter timeline events by kind with the query preserved across navigation, plus tests and a clear empty state. Ask Kiro to use the checked-in Spec, a real PostFileSave Hook, and actual MCP `tools/call` invocation. Capture native logs, commit diff, execution timestamps, and screenshots or screen recording. None have been captured here.

## Hard limitations

The demo shared secret is not user identity. The hash chain in a writable SQLite DB is not independently tamper-proof. The simulated record update has `external_effect:false`. The browser `site/` is not connected to the localhost reviewer. Keep Devpost and production gates NO-GO until their own independent receipts exist.
