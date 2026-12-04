# Build 11 — Public Ship Gate

This package is a **release candidate**, not evidence of public deployment.

## Commands (Windows)

From the project directory: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/Build11-Publish.ps1`. This is a **dry run** and will not create or push a repository.

After reviewing licensing, original-work provenance, and staged content, optionally rerun with `-Publish`. Requires GitHub CLI (`gh`) authenticated to the **freshcanibowl** account. The command is deliberately fail-closed if any target repository already exists, and never force-pushes.

## GitHub Pages

After a successful push, GitHub > Settings > Pages > Source: GitHub Actions. Then Actions > Publish safe synthetic browser demo, verify green run, obtain actual URL from deployment. Only submit an observed URL, not a predicted one.

## Kiro Native Runtime Proof

Open this folder in Kiro IDE and run the two MCP tools using a real tool call. Run a Specs-driven code change and verify `PostFileSave` hook triggers automatically. Capture timestamped screenshots/logs showing exact tool results. Never report unobserved outcomes as PASS. Do not place secrets or customer data in screenshots or public evidence.

## Devpost GO/NO-GO

Requirements: (1) official eligibility and new-work confirmation; (2) public GitHub, license, root `.kiro`; (3) accessible functional demo, clearly labeled browser synthetic; (4) video <3 minutes and public YouTube; (5) Kiro usage write-up and actual evidence; (6) required fields. Browser demo is not a real MCP client, so demonstrate MCP separately in video.

## IP safety

Build 01-10 files are inherited from the previous release candidate. Verify all creation dates and provenance against the October 30, 2026 entry eligibility threshold before submission. Never falsify original creation dates.
