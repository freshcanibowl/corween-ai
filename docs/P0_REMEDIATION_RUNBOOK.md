# CoAi P0 — Independent Test and Submission Gates

## Separation of claims

- **Verified by local test:** SQLite shares data between a real Python MCP subprocess and a real local HTTP server. Exact digest approval, denied execution without approval, denied invalid local capability, replay and tamper rejection, concurrent exactly-once sandbox effect.
- **Not verified:** Kiro IDE actually running MCP, Kiro Specs-to-Code, Kiro file-save Hook, remote GitHub content, Pages live, authentication, real human identity, real-world external tool effect, immutable audit, Devpost submission.
- **Explicit non-production boundary:** synthetic pet observation, loopback HTTP server only; no payments/healthcare decisions/customer data.

## Windows PowerShell quick checks

From project root:

```powershell
py -3 -m unittest discover -s tests -v
py -3 scripts/build07_mcp_stdio_smoke.py
```

To run human-in-the-loop manually, open **three PowerShell terminals**:

Terminal 1 — set a synthetic demo capability and run local approval API:

```powershell
$env:COAI_TRUSTED_DB = "$PWD\.coai-local\trusted.sqlite3"
$env:COAI_DEMO_APPROVER_TOKEN = 'replace-with-a-random-local-demo-secret'
py -3 -m aaf.server
```

Terminal 2 — run MCP server with the same absolute DB path:

```powershell
$env:COAI_TRUSTED_DB = "$PWD\.coai-local\trusted.sqlite3"
py -3 -m aaf.mcp_server
```

Use your MCP client to call `coai_propose_trusted_action`, copy `id` and `contract_hash`; prior to approval `coai_execute_approved_action` must return `isError=true`.

Terminal 3 — independently approve the **exact** digest (do not paste a real secret into screenshots):

```powershell
$env:COAI_DEMO_APPROVER_TOKEN = 'replace-with-a-random-local-demo-secret'
$id = '<real action id from MCP>'
$contractHash = '<actual contract_hash from MCP>'
$body = @{contract_hash=$contractHash} | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8765/trusted/actions/$id/approve" -Method Post -Headers @{'X-CoAi-Approval-Token'=$env:COAI_DEMO_APPROVER_TOKEN} -ContentType 'application/json' -Body $body
```

Then repeat MCP `coai_execute_approved_action` (must return `external_effect=false`); try twice (second must reject). Call `coai_verify_trusted_audit` and capture raw tool responses.

**Privacy:** Token must not be committed, recorded, or shared. If using Kiro, configure `COAI_TRUSTED_DB` as a local environment variable and open the project directory before launching Kiro; never claim Kiro verified until actual IDE receipts exist.

## P0 GO/NO-GO

| Gate | Minimum evidence | Current verified state |
| --- | --- | --- |
| Local Python regression | executable unittest log | PASS, see local evidence |
| Cross-process MCP+HTTP slice | real child process + HTTP tests | PASS, synthetic only |
| Negative security tests | denied fake token/digest/replay/expiry | PASS in test harness |
| Kiro native runtime | actual Kiro UI or transcript and MCP output | PENDING |
| Kiro spec/hook | actual Kiro edits and hook log | PENDING |
| GitHub public full source | independently fetched remote SHA and `.kiro/` | PENDING |
| Public integrated demo | browser externally executes same trusted flow | PENDING |
| Human identity verification | real auth/consent/roles | NOT IMPLEMENTED |
| Immutable audit / independent anchoring | external independent cryptographic proof | NOT IMPLEMENTED |
| Video and Devpost | public URL, submitted receipt | PENDING |

**Submission judgment:** NO-GO pending mandatory remote and Kiro evidence. No synthetic tool should ever be described as a real external action.
