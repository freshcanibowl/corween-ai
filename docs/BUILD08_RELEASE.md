# CoAi Build 08: Public showcase and release gate

## What is public
- `site/` is a functional browser-only, synthetic-data simulation for judges. No persistent backend, real authentication, Kiro IDE, or MCP tool execution occurs in this public site.
- `python -m aaf.server` is only for localhost; DO NOT expose it publicly without authenticated, isolated, persistent architecture.
- `aaf/mcp_server.py` is tested locally over stdio, not verified in Kiro IDE yet.

## Publish
1. Run `python -m unittest discover -s tests -v` and `python scripts/build08_gate.py`.
2. Inspect repository for secrets, licenses, code provenance, and preexisting work.
3. Initialize a **new** git history in this directory only, and push to a **new public** `coai-kiroween-2026` GitHub repo after reviewing all changes.
4. Enable Settings > Pages > Source: GitHub Actions. Run workflow `Publish safe synthetic browser demo`.
5. Check actual GitHub Pages URL and demo by creating, approving, rejecting and verifying an audit chain.
6. Record actual Kiro Specs/Steering/Hooks/MCP work as honest receipts with dates; never mark them PASS based solely on local Python tests.

## Required external gates
- Kiro runtime: PENDING.
- GitHub URL: PENDING until actually created.
- Pages URL: PENDING until deployed and opened.
- Public demo is an *illustration* of the core idea, not an end-to-end Python backend demonstration. Judges should also be given local backend instructions.
- Devpost submission and eligibility confirmations: PENDING.
