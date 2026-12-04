# Build 20 — GitHub CI security gate

This build preserves Build 19's fail-closed audit protection and 150 passing
Python tests, without implementing the Kiro-reserved Audit Timeline filter.

## What was added
- `.github/workflows/python-security-gate.yml`: GitHub Actions on push to
  `main` when engine/tests/workflow change, on pull requests, and manual runs.
  Uses Python 3.11 and 3.12 with **read-only** repository permissions.
- `scripts/ci_security_gate.py`: runs all Python regression tests against a
  temporary SQLite database, discarding any inherited demo reviewer token.
- Independent Kiro acceptance tests are deliberately excluded from ordinary CI;
  the current expected status is 2/8 PASS, 6 FAIL. They must be run in Kiro's
  real development workflow and show 8/8 after authentic code implementation.

## Local verification
`python scripts/ci_security_gate.py`

## Status and release restrictions
- Local regression gate: PASS (150/150 on this Build 20 source at packaging).
- CI on actual GitHub hosted runner: NOT RUN — dedicated repo uncreated.
- Kiro IDE Spec-to-Code, Hook and MCP receipts: NOT VERIFIED.
- Kiroween New Projects Only eligibility: NOT VERIFIED; inherited CoAi modules
  require disclosure and organizer clarification.
- This release does not deploy the local reviewer as a public service.
- `site/` is a separate synthetic browser illustration; do not claim it is
  backend-connected.
- Do not publish the ZIP as a qualified submission without independent review.
