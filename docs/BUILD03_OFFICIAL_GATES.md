# CorWeen AI Build 03 — Official Eligibility / Native Development Gate

## Status at handoff
- Brand: CorWeen AI; category proposal: Frankenstein.
- Current deliverable: isolated, synthetic, localhost-only trusted execution + Judge Lab.
- Core suite: 128/128 PASS in build environment (re-run on recipient machine).
- Genuine native Kiro Spec-to-Code, PostFileSave Hook and MCP tool invocation: PENDING.
- This build's red-first event filter acceptance: intentionally FAIL before Kiro edits.
- Devpost public app, public YouTube, full GitHub source and actual submission: NOT VERIFIED.

## First-party official requirements (source: Kiroween 2026 official rules and Devpost Resources)
- Entry project created during official submission window (Oct 30-Dec 4, 2026). Preexisting material must be disclosed.
- Real usage of Kiro IDE, CLI, Web, or Crew must be evidenced, not inferred from a `.kiro/` folder.
- Public GitHub repository must include full source, LICENSE, root `.kiro/` with specs/hooks/steering, reproducible install/run steps.
- Working application accessible to judges, public YouTube demo <3 min, and English explanation of how Kiro was used.
- Submission deadline Dec 4, 2026 2 PM PT = Dec 5, 2026 06:00 MYT.

## Machine-checkable gates versus externally verified evidence
| Gate | How to test | What it does NOT prove |
|---|---|---|
| Baseline regression | `python -m unittest discover -s tests -q` | Kiro native use |
| Red/green feature contract | `python -m unittest discover -s kiro_tasks/acceptance -v` | Who authored the feature |
| Source diff and raw evidence file presence | `python scripts/native_evidence.py check` | Attribution to Kiro |
| Kiro native evidence | inspect genuine Kiro session, auto-Hook, MCP response | Judge eligibility without provenance |
| Originality | file-level creation history, old source disclosures, license review | Automatic acceptance by Devpost |
| Public release | GitHub remote tree + license recognition + judge app URL | Formal Devpost submission |

## Source provenance warning
This project builds on the prior CoAi prototype and may share concepts with older EvidenceKit modules. Rename, packaging and Git commit dates are NOT proof the work is new. Maintain and independently verify `docs/hackathon-build/origin-ledger.csv`; seek organizer clarification for ambiguous preexisting modules.

## Kill criteria
- Ineligible project start/provenance or undisclosed substantial old implementation.
- No genuine Kiro development evidence before deadline.
- No judge-accessible app, complete source tree or public video before deadline.
- Any temptation to portray localhost shared-token approval as verified identity, or hash-chain audit as external immutability.
