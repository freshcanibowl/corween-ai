# CoAi Build 07 — Kiro Runtime & GitHub Release Gate

## Boundary
This package uses synthetic input only. Local protocol tests are not Kiro runtime evidence. No production or remote configuration is performed.

## Windows
Run `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Build07-Verify.ps1` from the extracted project root.

## Kiro runtime validation
1. Open THIS repo root in Kiro IDE.
2. Ensure `python -m aaf.mcp_server` works in the IDE's Python environment. The workspace `.kiro/settings/mcp.json` is scoped to this repo.
3. Confirm Kiro connects to `coai-synthetic-readonly` and lists `coai_preview_care_action` and `coai_verify_demo_audit`.
4. Ask Kiro to invoke both with synthetic inputs, capture the actual tool responses and sanitized log/screenshots.
5. Inspect Agent Hooks panel. The `.kiro/hooks/run-tests.json` now follows current v1 `PostFileSave` + `action` shape. Trigger an agent-driven save to `aaf/*.py`, confirm test command automatically ran; preserve unedited logs.
6. Record outcomes in `evidence/KIRO_RUNTIME_RECEIPT_TEMPLATE.md` without inventing timestamps, tool outcomes or commit IDs.

## Release checklist (not performed automatically)
- Verify official 2026 rules, eligible status and start date of code creation.
- Review public license scope and third-party / pre-existing code disclosure.
- Check for credentials, private records and generated secrets. Existing lightweight preflight does not replace gitleaks.
- Manually initialize git only if not already a repo. Review `git status` and `git diff --cached`, then commit.
- Create a NEW public repo only after security review, never push any existing project repo.
- Verify repo visibility, root `.kiro/`, source, license, demo, public YouTube video, and Devpost receipt.

## Current classification
Local subprocess protocol evidence: testable offline. Kiro connection/Hook usage: pending real user run. GitHub and deployment: pending.
