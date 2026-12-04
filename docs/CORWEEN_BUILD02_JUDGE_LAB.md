# CorWeen AI — Build 02: Single-session Judge Lab

## What exists (verified locally)

The existing localhost-only Reviewer app now serves `/lab` as an interactive **sandbox-only** demonstration. It uses the same `ManagedRecordFirewall` SQLite execution engine as the existing Reviewer and MCP tools; no screenshot or browser mock is substituted for the backend. The test suite covers an HTTP-driven end-to-end flow including a true SQLite state change. A standalone synthetic control record `DEMO-CARE-001` is the only mutable target.

1. Browser `GET /lab`: view current record state.
2. Browser `POST /lab/propose`: construct a new exact Action Contract with `expected_version` read from the sandbox database. A disallowed value is denied.
3. Browser `POST /lab/execute`: before approval responds 409, no record change.
4. `GET /review?action_id=...`: shows the contract and SHA-256 digest. The human demo reviewer types a locally configured shared token and the exact phrase `APPROVE EXACT ACTION`.
5. Browser `POST /lab/execute`: after approval, an explicit **separate** request performs the sandbox execution once and returns a before/after receipt.
6. Browser repeats `POST /lab/execute`: responds 409; record version is unchanged.
7. `GET /timeline?action_id=...`: shows proposed, approved and executed events after verifying the **complete global SQLite event hash chain**.

**Not real human identity**: approval authenticates possession of a local demonstration shared secret, not a named person. **Not immutable audit**: the hash chain is not externally anchored and a database administrator can rewrite it. **Not an online security service**: don't bind the reviewer to anything except 127.0.0.1, don't expose this server by a tunnel or deploy it to the Internet. **Not Kiro-native evidence**: use actual Kiro IDE/CLI/Crew to modify a specified feature and separately preserve genuine Kiro session, Hook, and MCP tool results.

## Windows run (one command)

From the `corween-ai` project root:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-CorWeen-JudgeLab.ps1
```

The script sets a separate DB path under `.coai-local/`, reads a local-only reviewer token interactively, and starts the Reviewer on `http://127.0.0.1:8766/lab`. **Do not paste the token in chat, GitHub or logs.**

### Repeat tests

```powershell
py -3 -m unittest discover -s tests -q
```

Expected number for this frozen build: 128 tests. Test count is not proof that Kiro has run or that the system is deployable.

## Kiro-native development (still pending)

Open this very project in the real Kiro application. See `.kiro/specs/corween-ai-native-sprint/` and `docs/CORWEEN_KIRO_PROMPT.md`. The remaining **Audit Timeline Event Filter** is reserved for Kiro to implement. Capture the original Kiro code diff, real PostFileSave Hook auto-trigger, and actual `coai_verify_record_audit` tool call through Kiro MCP, not through a manual subprocess.

## Official submission gate

This local product flow advances Design/Presentation readiness but does **not** meet Kiroween submission requirements by itself. Check the actual official rules at https://kiroween.devpost.com/rules, original creation/provenance dates, the public GitHub with root `.kiro/` and LICENSE, a judge-accessible working app or test build, a public video under 3 minutes, and a truthful Kiro development write-up. Do not publish any .coai-local files or reviewer credentials.
