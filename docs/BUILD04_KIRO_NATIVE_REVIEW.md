# CorWeen AI Build 04 — Kiro Native Red → Green Evidence

This is a **local verification handoff**, not a claim of Kiro implementation.

## Source and rules

- Category: **Frankenstein** (planned).
- Official Kiroween 2026: new project during 2026-10-30 through 2026-12-04 14:00 PT. Disclose all pre-existing code/work. Rename does not prove originality.
- Require real Kiro IDE/CLI/Web/Crew contribution, root `.kiro/`, open-source LICENSE, public complete GitHub, accessible working app, public YouTube demo under 3 minutes, original Kiro write-up, accessible testing through judging.
- `docs/hackathon-build/origin-ledger.csv` deliberately remains `PENDING` until factual provenance verified.

## Windows one-command baseline

From project root **before Kiro changes**:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\CorWeen-Build04-Gate.ps1 -Mode baseline
```

Check `.coai-local/build04/baseline_report.json`. Expected original regression GREEN and separate acceptance RED. This is a *local* result.

If this is a fresh workspace, preserve a once-only SHA baseline before Kiro modification:

```powershell
py -3 scripts/native_evidence.py baseline
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Prepare-Kiro-Native.ps1
```

**Do not delete or overwrite existing Kiro baselines.** Configure Kiro IDE to connect/reconnect the CoAi MCP server and verify that its Python PostFileSave Hook is enabled. Do not publish the machine-specific MCP configuration.

## Real Kiro-only task

Give Kiro `docs/CORWEEN_KIRO_PROMPT.md`. Kiro must implement timeline `kind` filter by changing `aaf/reviewer.py` and adding tests **under `tests/`**. Do not edit `kiro_tasks/acceptance` to force green. The real Kiro session must show an actual code diff, Hook auto-trigger, and `coai_verify_record_audit` called through Kiro's MCP interface.

Save original evidence *privately* to `.coai-local/native-proof/` as:

- `kiro_spec_session.txt`
- `kiro_hook_output.txt`
- `kiro_mcp_response.json`
- `kiro_development_notes.md`

The filename alone is never proof; inspect original session and tool metadata. Remove secrets/private machine paths before creating a *separate sanitized public summary*.

## Windows one-command post-Kiro

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\CorWeen-Build04-Gate.ps1 -Mode postkiro
py -3 scripts/native_evidence.py check
```

Expected **only after real Kiro changes**: regression GREEN; 8/8 acceptance GREEN; baseline + raw evidence present; both checking tools require **manual verification of origin**. If acceptance remains RED, return `NO_GO` and keep Kiro task pending.

## Publish safely

Once real Kiro evidence and provenance reviewed:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Restore-Public-MCP.ps1
py -3 scripts/check_kiro_public_config.py
py -3 scripts/kiro_release_snapshot.py
```

Review `.gitignore`, `git status`, pending files, license, third-party attribution and secrets. Never publish `.coai-local/`, approval tokens, or unsanitized native proof. **Do not overwrite** the existing public repository README without reconciling its separate CoAi Knowledge & Skills content and history.

## Non-negotiable gates

| Area | Target | Automated evidence | Native proof? |
|---|---|---|---|
| Existing code | tests GREEN | local unittest logs | no |
| New timeline filter | acceptance 8/8 GREEN | local unittest logs | no |
| Kiro implementation | actual Kiro-generated diff | local baseline checksum supports delta | Kiro session required |
| Kiro Hook | actual auto-run | hook log supports outcome | Kiro Hook panel/session required |
| Kiro MCP | genuine Kiro-side tool invocation | local subprocess insufficient | original Kiro MCP transcript required |
| New-project eligibility | verifiable provenance | source ledger alone insufficient | original history/source evidence required |
| Public submission | GitHub+app+video+writeup | URL checks | external URLs and Devpost receipt required |

`MANUAL_REVIEW_REQUIRED` is not `KIRO_NATIVE_PASS`.
