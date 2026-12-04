# CorWeen AI — Build 06 provenance review (evidence-led)

## Finding

The independent source-lineage scan compares five current core paths with the supplied earlier CoAi / CorWeen ZIP snapshots. It provides actual SHA-256 byte comparisons in `local-source-lineage-observations.json`.

- `aaf/managed_record.py`: identical content exists in earlier CoAi archives.
- `aaf/mcp_server.py`: identical content exists in earlier CoAi archives.
- `aaf/server.py`: identical content exists in earlier CoAi archives.
- `.kiro/settings/mcp.json`: identical content exists in earlier CoAi archives.
- `aaf/reviewer.py`: earlier CoAi archives contain a version, but current bytes differ; this **does not** mean the file was created from scratch.

## What this does *not* prove

Archive file timestamps and the date on a ZIP entry cannot establish the first creation date or ownership of an entire module. Content match only establishes reused / inherited content exists across two snapshots. Git metadata is more useful if corroborated with original commits, but author/committer dates can also be altered. The organizer, not this script, ultimately decides new-project eligibility.

## Official rules risk

Kiroween 2026 only admits newly created projects during the 2026-10-30 through 2026-12-04 submission period. Pre-existing frameworks/libraries/templates can be used with appropriate disclosure. We must avoid describing pre-existing CoAi modules as wholly new CorWeen code without reliable evidence.

## Required next evidence

1. For each ledger row, obtain first source-control commit / raw file origin, and any earlier 2026-10-30 snapshot; preserve verifiable links or locally inspectable commit hashes.
2. Separate **existing code retained** from **new CorWeen-specific features** (e.g. Judge Lab) and establish their actual creation history.
3. Record external open-source sources and licenses, if any, separately.
4. Do not mark `origin-ledger.csv` VERIFIED until evidence is reviewed; keep `OFFICIAL_NEW_PROJECT_GATE=PENDING`.
5. Where substantial pre-October-30 project work is present, ask the organizers to clarify whether the independently built post-October-30 submission satisfies the new-project rule before claiming eligibility.

## Kiro proof and shipping

- Kiro Timeline Filter: expected RED 2/8, pending actual Kiro implementation.
- Actual Kiro IDE, Hook and MCP proof: PENDING.
- Public repo: recent connected check showed only a README on `main`, not the complete product.
- Do not publish raw local audit databases or Kiro sessions; scrub all secrets and machine paths.

## Decisions

**Why Continue**: Clear technical demo and a strong, testable low-risk synthetic boundary. Keeping code provenance transparent is the best path to eligibility review.

**Stop/Kill**: If materially pre-existing project code cannot be permissibly used as a new submission after official clarification, do not submit it under a false new-project claim. Continue independently as an ordinary product if worthwhile.
