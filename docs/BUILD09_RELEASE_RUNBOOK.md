# CoAi Build 09 — public release runbook

## Boundary and truth-in-demo

- `site/` is a **browser-only synthetic simulation**. It does not exercise the Python MCP server or persist actual user records.
- `aaf/` is a **local-only proof of concept**. It has no production authentication or tenant isolation and must not be exposed publicly.
- `.kiro` files and local MCP protocol tests are **not** evidence that Kiro IDE was used. Save actual in-IDE screenshots, tool outputs, and hook logs before claiming Kiro usage.
- The project was started during the competition period; disclose prior product concepts and any pre-existing source used. Verify this claim against first real repository commit and provenance evidence.

## 1. Local preflight

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\Build09-Verify.ps1
```

Preflight is a heuristic only. Manually review source files, licenses, `.kiro/`, tracked assets, any commit history, and business IP before publishing.

## 2. Publish an independent, *empty* GitHub repo

Do not fork/import any CAIOS, CARLi, PAIR or CaniPay repo. In GitHub UI create a **new empty** public `coai-kiroween-2026` repository under the intended owner. Do not initialize README, license or gitignore remotely; these exist locally.

In a clean Build09 checkout, after reviewing `git status` and `git diff --cached --stat`:

```powershell
git init
git branch -M main
git add .
git status --short
git diff --cached --stat
git commit -m "build09: CoAi synthetic demo and Kiro integration scaffolding"
git remote add origin https://github.com/freshcanibowl/coai-kiroween-2026.git
git push -u origin main
```

If a remote already exists, **STOP** and inspect it; do not overwrite or force push. If git user identity is missing, configure local repo author only after choosing the correct identity. Do not run the push unless repo owner, public release scope and source disclosures have been verified.

## 3. GitHub Pages

GitHub repo → Settings → Pages → Build and deployment → **GitHub Actions**. In Actions manually run `Publish safe synthetic browser demo` if push path filters did not trigger. Verify the workflow completion; open the URL returned in the environment deployment. Do not guess the URL.

## 4. Native Kiro evidence (separate gate)

Open this repo folder in Kiro IDE. Capture (a) successful workspace MCP connection, (b) actual `tools/list` and `tools/call` output, (c) spec-driven file change with diff and timestamp, (d) actual PostFileSave hook triggered and test output. Redact all sensitive values. Record dates and evidence paths in `evidence/KIRO_RUNTIME_RECEIPT_TEMPLATE.md`.

## 5. Devpost release gate

**NO-GO** until the public GitHub, public browser demo URL, native Kiro-use evidence, tested instructions, licensing/provenance disclosures, and <3-minute public YouTube demo have been verified. Judges should know the static site is a simulation and Python MCP is local-only.
