# CorWeen AI Build 05 — Official Eligibility and Publication Preflight

## Principle: stop unsupported claims

Kiroween 2026 Official Rules require a working project built with Kiro during the 2026-10-30 to 2026-12-04 submission period, with pre-existing work disclosed. An independent brand, ZIP, modified README, or git commit date is **not** by itself proof that the underlying work is new. Only the organizers can make the final eligibility decision.

Our original synthetic engine passes local tests; official originality, Kiro-native implementation, public source, deployed app and Devpost submission remain unverified. The previous README statement `Built from scratch for the 2026 submission period` was replaced with a qualified factual status because it lacked supporting provenance evidence.

## Current evidence matrix

| Requirement | Current factual status | Closing evidence |
|---|---|---|
| New project after Oct 30 | PENDING | dated original code creation and reuse/disclosure records per component |
| Working application | LOCAL ONLY | localhost Judge Lab test, stable reviewer test build |
| Real Kiro development | PENDING | actual Kiro session + source diff + Hook execution + MCP tool response |
| Root `.kiro/` specs/hooks/steering | PRESENT LOCAL | verify on public GitHub |
| Open-source LICENSE | PRESENT LOCAL | verify on public GitHub, audit third-party provenance |
| Public GitHub complete source | PENDING | remote tree incl. `.kiro/`, runnable instructions, commit SHA |
| Functional judge app URL/test build | PENDING | externally accessible demo or working downloadable build with clear instructions |
| Public YouTube under 3 min | PENDING | working application capture and public video URL |
| English Kiro writeup | DRAFT/PENDING | accurate only-verified native evidence |
| Devpost submission | PENDING | submission receipt |

## Release safety gate

From the repo root:

```powershell
py -3 scripts/corween_eligibility_audit.py
```

Expected now: `gate: NO_GO`, with `unverified_origin_row_2` through `unverified_origin_row_6`. Do not turn those to VERIFIED without original, dated supporting evidence. The script does not examine git history or prove actual creation dates, and `READY_FOR_MANUAL_REVIEW` does not imply official eligibility.

Script also checks: missing required `.kiro/`/LICENSE/source files, machine-specific MCP paths and broad auto-approval, likely secrets, `.env` and private local output, and symlinks. It intentionally does **not** automatically push to GitHub.

## Provenance collection checklist

For each `docs/hackathon-build/origin-ledger.csv` row:

1. Original creation artifact (git blob, commit, dated local snapshot, or source document) tied to the precise module.
2. Classification: authored during period; standard starter/framework; permitted third-party OSS; earlier internally owned code; uncertain.
3. Exact reused snippets or source dependencies; permission/license and acknowledgement needed.
4. Honest source evidence link/path, *not* the ZIP file's mtime alone.
5. If component was substantially created before 2026-10-30, disclose this explicitly and request official Devpost clarification before claiming eligibility.

Use **PENDING** until verified; avoid altering dates or history to satisfy criteria.

## Kiro Red→Green must remain independent

Kiro should edit `aaf/reviewer.py` and new tests under `tests/` implementing the Event Filter. Keep `kiro_tasks/acceptance/test_timeline_filter_acceptance.py` unchanged. Existing 8 tests currently 2/8 PASS; the remaining six are genuine failures.

```powershell
py -3 -m unittest discover -s tests -q
py -3 -m unittest discover -s kiro_tasks/acceptance -q
```

After **genuine** IDE execution, save the native session, Hook auto-trigger, actual MCP call, and code diff privately, then run Build04 Gate. A manually written log is not Kiro provenance.

## Public GitHub protection

Existing GitHub repository `freshcanibowl/coai-kiroween-2026` is a separate initial CoAi Knowledge & Skills readme. **Do not force-push/overwrite that history** without reconciling its meaning and ownership. Prefer a new `corween-ai-kiroween-2026` public repository if you want clear branding and clean history, but creation/publication is not recorded as done here. Any public initial push must first pass preflight plus independent human review of staged files and licensing. Do not upload `.coai-local/`, credentials, native raw sessions, local SQLite, or machine-specific MCP settings.

## Release GO/NO-GO

- **GO to Kiro native development:** baseline tests valid and no production integrations.
- **NO-GO to claim official eligibility:** origin ledger incomplete and source ancestry not independently demonstrated.
- **NO-GO to claim native Kiro usage:** actual IDE/CLI execution receipts not provided.
- **NO-GO to publish local Reviewer directly:** demonstration shared token is not verified human auth; local SQLite audit is not externally immutable.
- **NO-GO to final Devpost submit:** until public complete source, judge access, English writeup, under-three-minute public YouTube and actual submission receipts exist.

Official rules: https://kiroween.devpost.com/rules
Resources: https://kiroween.devpost.com/resources
