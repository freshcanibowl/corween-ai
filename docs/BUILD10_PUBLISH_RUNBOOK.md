# Build 10 — Verified public-release runbook

## Rules: no old repos, no production connections

The browser-only `site/` folder is a **synthetic simulation**; it does **not** run the Python MCP service. The Python API is localhost-only and must not be exposed publicly without authentication, durable tenancy and security review.

## 1. Windows offline verification
Run `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Build10-Verify.ps1` from repo root. The submission gate is expected to remain **NO_GO** until independent human evidence is collected.

## 2. Create a new public repository (manual GitHub action)
Visit https://github.com/new while signed in as `freshcanibowl`; create empty **public** repo named `coai-kiroween-2026` without README, gitignore or license templates. Do not overwrite an existing repository. Review LICENSE and the source-code origin before making it public. Check there are no real client data, tokens, or proprietary code.

## 3. Version-control checks and first push

```powershell
Set-Location "$env:USERPROFILE\Downloads\CoAi_Build10_Run\coai-kiroween-2026"
if (Test-Path .git) { throw 'Existing git history: inspect before proceeding' }
git init
git branch -M main
git add .
git diff --cached --stat
git status --short
# Inspect staged content, then only if approved:
git commit -m 'build10: CoAi independent Kiroween release candidate'
git remote add origin https://github.com/freshcanibowl/coai-kiroween-2026.git
git push -u origin main
```

Do not push if the secret scan, legal review or project origination review fails. This repo does not contain proof of Kiro usage by itself.

## 4. GitHub Pages
Repo Settings > Pages > Source: GitHub Actions. Trigger the `Publish safe synthetic browser demo` workflow, check Actions successful and visit its actual Pages URL. Test create, approve, reject, and audit steps in a private/incognito session. Document that the live browser demo is synthetic.

## 5. Kiro real evidence
Use Kiro IDE with this workspace. Capture tool server **connected** state, actual MCP `tools/list` and `tools/call` responses, a Kiro Spec-driven change, and one **automatically** triggered file-save Hook test run. Save sanitized screenshots/logs under `evidence/kiro/`, not empty placeholders. An offline test is not a Kiro IDE receipt.

## 6. Final gate and Devpost
Copy `evidence/build10_submission.example.json` to `evidence/build10_submission.json` and fill only verified information. Paths to Kiro receipts are relative to repo root. Run `py -3 scripts/build10_submission_gate.py`. A GO means all *declared evidence fields* are present, **not** a guarantee of contest eligibility. Submit public GitHub, live demo, under-3-minute public YouTube video, Kiro use writeup, preexisting code disclosure, and legal eligibility declarations through Devpost. Verify the final Submitted status and timestamp in the actual platform.
