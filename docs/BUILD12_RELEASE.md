# Build 12 — Public release handoff

## Verified here
- Local 49-test regression suite
- Local synthetic MCP subprocess test
- Conservative secret filename / obvious credential string scan

## Not verified
- Actual Kiro IDE Agent/tool/hook execution
- GitHub repository creation, GitHub Actions status, Pages accessibility
- Public YouTube video and Devpost submission

## Do not publish without
1. Review all files, MIT license ownership, third-party assets and disclosure of pre-existing work. Eligibility requires new project developed during the 2026 event period. Confirm with official rules.
2. `gh auth status` and **active `gh api user --jq .login` must equal `freshcanibowl`**. If not, change account before running any publish action.
3. Run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/Build12-Publish.ps1` for dry-run, then add `-Publish` only once reviewed. Never force-push.
4. After publish, open repo in browser; Settings > Pages > GitHub Actions, inspect workflow run and live URL. Note: Pages site is synthetic browser-only, not MCP or authenticated service.
5. Open repo in Kiro IDE, make actual documented spec-driven change, exercise MCP tools and file-save hook. Save screenshots / logs without secrets, and name timestamps. A static `.kiro` directory does not establish actual Kiro usage.
6. Record publicly viewable YouTube demo under 3 minutes; include working software and distinguish browser simulation from local stdio MCP.
7. Only then fill Devpost and verify Submitted state and submission timestamp.

## Reviewer positioning
- User-facing demo: static browser simulation for a toy pet-care approval workflow.
- Backend: local Python demo-only API; do not expose to internet.
- MCP: synthetic local stdio tools. No real clinical decisions, pets, accounts, or payments.

## Current state
GITHUB=PENDING; PAGES=PENDING; KIRO_RUNTIME=PENDING; VIDEO=PENDING; DEVPOST=NO_GO.
