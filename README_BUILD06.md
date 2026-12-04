# CoAi Kiroween 2026 — Build 06

This build packages an **offline reproducible release preflight** and an **honest Kiro runtime evidence template**. Build05 remains the functional baseline. No Kiro interaction, public GitHub publishing, deployment, or Devpost submission is claimed.

Windows (new empty folder): extract ZIP then run `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Build06-LocalGate.ps1` from the project root. Script does not write to external systems.

See `docs/BUILD06_RELEASE_GATE.md` for manual gates. The existing MCP server is not yet proven against Kiro's actual transport requirements.
