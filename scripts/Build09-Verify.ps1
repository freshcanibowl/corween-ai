$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
py -3 -m unittest discover -s tests -q
if ($LASTEXITCODE -ne 0) { throw "BUILD09_UNIT_GATE_FAILED" }
py -3 scripts\build07_mcp_stdio_smoke.py
if ($LASTEXITCODE -ne 0) { throw "BUILD09_MCP_GATE_FAILED" }
node --check site\app.js
if ($LASTEXITCODE -ne 0) { throw "BUILD09_JS_GATE_FAILED" }
py -3 scripts\build09_release_gate.py
if ($LASTEXITCODE -ne 0) { throw "BUILD09_RELEASE_GATE_FAILED" }
Write-Host "BUILD09_OFFLINE_GATE=PASS"
Write-Host "KIRO_NATIVE_GATE=PENDING"
Write-Host "GITHUB_REMOTE_GATE=PENDING"
Write-Host "PAGES_LIVE_GATE=PENDING"
Write-Host "DEVPOST_SUBMISSION_GATE=PENDING"
