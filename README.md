# CorWeen AI — Human-Controlled Execution Firewall

**Kiroween 2026 | Proposed category: Frankenstein | Status: local prototype, submission NO-GO**

> An agent wants to change a protected record. CorWeen AI binds the exact action to a policy decision and explicit sandbox approval; unauthorized, expired, altered and replayed executions are rejected.

CorWeen AI is the **new public product name** of the Kiroween entry previously described as CoAi. The `aaf` Python package and `coai_*` MCP identifiers remain compatibility interfaces; do not rename these during the first brand sprint. The historical CoAi work and any pre-existing components must be traced in `docs/hackathon-build/origin-ledger.csv` before declaring eligibility. **Renaming is not evidence of new-project eligibility.**

## Kiroween 2026 — Existing Work Disclosure and New-Project Boundary

CorWeen AI is a Kiroween 2026 submission candidate that develops a human-controlled execution experience for AI agent actions. It **incorporates and adapts portions of our earlier CoAi engineering prototypes**. We are not presenting those inherited components as code newly created during the event.

The known reused or predecessor components are:

| Current file | Earlier source / nature of reuse |
| --- | --- |
| `aaf/managed_record.py` | Managed-record action-contract, policy, approval, execution and audit implementation with a byte-identical predecessor in an archived CoAi engineering ZIP. |
| `aaf/mcp_server.py` | MCP tool adapter with a byte-identical predecessor in archived CoAi engineering material. |
| `aaf/server.py` | HTTP service code with a byte-identical predecessor in archived CoAi engineering material. |
| `aaf/reviewer.py` | Reviewer user interface and routes developed from a prior CoAi reviewer; the current file has subsequent changes. |
| `.kiro/settings/mcp.json` | MCP configuration with a byte-identical predecessor in archived CoAi material. |

The CoAi implementation and the `aaf` / `coai_*` compatibility identifiers are retained where relevant. The CorWeen AI name and this README's branding are not themselves evidence of an entirely new application. File-level observations and unresolved first-creation dates are recorded in `docs/hackathon-build/origin-ledger.csv` and the available provenance review documents. Those documents are supporting engineering records; we do **not** claim first-creation dates or complete provenance where not verified.

On November 27, 2026, the Kiroween organizers replied to our written question: a genuinely new application built during the October 30–December 4 submission period may include some of an entrant's earlier components **when the reuse is clearly disclosed in both the project description and the repository README**. Merely rebranding or incrementally improving an earlier project would **not** satisfy the New Projects Only rule. This is general rules guidance; **CorWeen AI has not received a project-specific eligibility approval**.

**Kiro participation status (updated 2026-12-05):** The Audit Timeline Event Filter (`kind` query-parameter filtering on `/timeline` in `aaf/reviewer.py`) was implemented in a Kiro IDE agent session using a spec-first, red-first workflow against the 8-test acceptance contract in `kiro_tasks/acceptance/` (previously 2/8 PASS, now 8/8 PASS; 158-item regression OK). Raw Kiro session records are exported to `evidence/kiro_spec_session.txt`, `evidence/kiro_hook_output.txt`, `evidence/kiro_mcp_response.json` and `evidence/kiro_development_notes.md`. Honest limitations of that evidence, stated in the files themselves and repeated here:
- `kiro_spec_session.txt` is the agent's own faithful reconstruction of the live session, **not** a raw IDE transcript export (the IDE build in use does not provide transcript export).
- The Hook receipt is an offline manual invocation of the documented hook command (`COAI_HOOK_PROVENANCE=UNVERIFIED`); the hook is not yet activated in the installed IDE.
- The MCP probe is a real stdio subprocess run, **not** an in-IDE MCP call.
- `scripts/native_evidence.py check` therefore reports `MANUAL_REVIEW_REQUIRED`: file presence and hash changes cannot authenticate Kiro origin; reviewers should verify the session records independently.
Non-Kiro assistance is also disclosed: pre-sprint Windows test-environment compatibility fixes (explicit sqlite3 close/commit in tests, symlink privilege skip) and the OAuth login step were performed with an AI coding assistant outside Kiro. The Kiro-implemented diff is limited to `aaf/reviewer.py` per `pre_kiro_baseline.json`.

**Demo status:** The Python/SQLite reviewer is a local synthetic sandbox, not a production authorization system. A static browser-only demo must not be described as a backend-connected app. Do not deploy the local approval server directly to the public internet. The local demo token is not verified human identity; the SQLite hash chain is not an externally immutable audit.


## Build 20 — CI security regression (not Kiro attestation)

Run `python scripts/ci_security_gate.py` locally. A read-only GitHub Actions workflow at `.github/workflows/python-security-gate.yml` runs the full synthetic Python regression on Python 3.11/3.12 for relevant source changes. The workflow is **not yet run on GitHub**, and passing does not establish Kiroween eligibility or actual Kiro IDE use. See `docs/BUILD20_CI_SECURITY_GATE.md`.

## Build 02 — Interactive Judge Lab (localhost only)

`http://127.0.0.1:8766/lab` now provides a complete browser-to-SQLite **synthetic** journey: propose → blocked without approval → inspect exact digest → approve → execute once → replay denied → audit timeline. Unlike the independent static site mock, this flow calls the actual sandbox firewall through the Reviewer HTTP process. Full instructions: [`docs/CORWEEN_BUILD02_JUDGE_LAB.md`](docs/CORWEEN_BUILD02_JUDGE_LAB.md). Windows: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-CorWeen-JudgeLab.ps1`. Do not deploy this Reviewer publicly; real Kiro runtime evidence is still pending.

## Demonstration boundary

- Local synthetic records only, no live customer or medical/pet care actions.
- Demo reviewer capability ≠ verified real human identity.
- SQLite audit hash chain ≠ externally anchored immutable audit.
- Static `site/` browser simulation ≠ backend-connected judge demo.
- Kiro Specs / Hooks / MCP configuration ≠ independently verified Kiro runtime use.

## Local verification (Python 3.10+)

```powershell
py -3 -m unittest discover -s tests -q
py -3 -m aaf.reviewer
# localhost: http://127.0.0.1:8766/
```

For shared MCP/Reviewer state and local demonstration tokens, use `docs/REVIEWER_LOCAL_RUNBOOK.md`. Do **not** expose the reviewer server to the public internet.

## Build 05 official eligibility and release preflight

Use `py -3 scripts/corween_eligibility_audit.py` to review source provenance, required Kiro assets and local publication hazards. It is designed to return **NO_GO** until documentary provenance is verified. See [`docs/CORWEEN_BUILD05_ELIGIBILITY_RELEASE.md`](docs/CORWEEN_BUILD05_ELIGIBILITY_RELEASE.md). Do not publish raw Kiro native logs or local approval secrets.

## Build order

1. Review `docs/CORWEEN_BUILD01_CHARTER.md` and `docs/hackathon-build/official-compliance.md`.
2. Record code provenance, date and third-party licenses in the origin ledger.
3. Open **this workspace** in the actual Kiro IDE and implement the pending Timeline Filter from `.kiro/specs/corween-ai-native-sprint/`.
4. Preserve genuine Kiro session, Hook trigger and MCP call receipts (scrub credentials).
5. Create a working judge-accessible full-stack demo, public GitHub with root `.kiro/` and LICENSE, and under-3-minute public YouTube demo.

Official deadline: **2026-12-04 14:00 PT = 2026-12-05 06:00 MYT**. See https://kiroween.devpost.com/rules.

## Historical engineering notes

# CoAi (AAF) — Kiroween 2026

Standalone synthetic prototype prepared for the 2026 submission period; module-level creation dates and any reused prior work remain subject to documentary verification. **Not a production system.** Synthetic pet observations only; no integrations with CAIOS/CARLi/PAIR/CaniPay/CaniBowl.

## Development gate
- Category: Frankenstein (proposed)
- Sponsor tooling: Kiro; Kiro use **not yet verified** by this repository package.
- Do not claim this scaffold is a completed submission or a working public demo.
- Status: local mock API and unit tests; approval and audit are illustrative and not secure for real deployments.

## Quick start (Python 3.10+)
```powershell
py -3 -m unittest discover -s tests -v
py -3 -m aaf.server
# GET http://127.0.0.1:8765/health
```

`POST /requests` with `{"owner":"demo-owner","pet":"Pika","observation":"ate less than usual"}` to create a synthetic care request. `POST /requests/<id>/approve` with `{"actor":"demo-owner"}`. `GET /requests/<id>` to inspect state. No authentication; demo only.

## Important
Local `owner` and `actor` strings are deliberately **not authentication**. The demo cannot perform healthcare decisions or real world care actions. Every execution is a synthetic simulated reminder; no external APIs.

Read `docs/PRD.md`, `docs/ELIGIBILITY_GATE.md`, `docs/ACCEPTANCE.md` and `.kiro/` before extension. For the event, publish a genuine licensed open source repo with actual tracked Kiro artifacts and a working public demo.


## Build 02 extension
Run `python -m unittest discover -s tests -v` or `scripts/Build02-Verify.ps1`.
Added idempotent creation via optional `Idempotency-Key` header, serialized transitions, deterministic `MockReminderTool`, fail-closed errors, and extra tests.
See `docs/BUILD02_SECURITY.md` for major remaining risks. **Demo only; never expose publicly.**


## Build 03 Kiro preparation
See `docs/BUILD03_RUNBOOK.md`. Run `scripts/Build03-Verify.ps1` on Windows. Kiro hook is disabled until manually validated; Kiro usage evidence remains pending.

## Build 04 — Agent Studio (local only)

Run `python -m unittest discover -s tests -v` and `python -m aaf.server` from this repo. Open `http://127.0.0.1:8765/` for the interactive synthetic approval demo. See `docs/BUILD04_RUNBOOK.md`. **Not for internet exposure or real data.**

## P0 remediation — Local shared execution slice

The new `aaf/trusted.py` is a **separate, synthetic local prototype** implementing canonical Action Contracts, digest-bound human approval (using a **local demonstration capability**, not true authentication), SQLite shared state between independent MCP and HTTP processes, one-time sandbox execution and limited hash-chain auditing. MCP tools include `coai_propose_trusted_action`, `coai_get_trusted_action`, `coai_execute_approved_action`, and `coai_verify_trusted_audit`. The public `site/` GitHub Pages interface **does not connect** to this slice. See `docs/P0_REMEDIATION_RUNBOOK.md`. Kiro IDE, Hooks, remote deployment, and real identity are **PENDING**.


## Build 03 — test-first native Kiro handoff

See [`kiro_tasks/README.md`](kiro_tasks/README.md) and [`docs/BUILD03_OFFICIAL_GATES.md`](docs/BUILD03_OFFICIAL_GATES.md).
The 128-test baseline is GREEN; the *separate* 8-test event-filter contract is intentionally RED before genuine Kiro implementation (6 known failures). This repository is not yet attested as built using Kiro.
