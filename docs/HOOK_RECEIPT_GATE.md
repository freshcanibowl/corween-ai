# Kiro Hook Receipt Gate (local only)

The workspace Hook uses `python scripts/kiro_hook_runner.py` on PostFileSave. It executes the complete unit test suite and records an event summary and test log in `.coai-local/native-proof/hook-events/`. All output is local and excluded by `.gitignore`.

**No automatic proof of Kiro provenance:** A developer can invoke the same command manually. To mark the Kiro Hook Gate PASS, an independent reviewer must corroborate a Kiro IDE session recording, the Hook panel with an observed trigger, a matching file save/diff, the Hook event receipt and the test run result. Never publish raw logs without reviewing for sensitive content.

Before public Git push, `python scripts/check_kiro_public_config.py` must return PASS. `Prepare-Kiro-Native.ps1` inserts Windows machine-specific paths into the tracked `.kiro/settings/mcp.json` locally. Restore only that file to the generic repository version before committing, after confirming no other important MCP edits need preservation: `git restore -- .kiro/settings/mcp.json`. Use this only on a disposable/reviewed checkout. Do not push local workspace paths.

The action must remain non-autoapproved. The local test receipts do not prove production security, user identity, external effect, or real Kiro IDE execution.
