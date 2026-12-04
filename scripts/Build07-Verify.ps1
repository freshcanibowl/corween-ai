$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
Write-Host "COAI_BUILD07_VALIDATION_START"
& py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "BUILD07_TESTS_FAILED" }
& py -3 scripts/build07_mcp_stdio_smoke.py
if ($LASTEXITCODE -ne 0) { throw "BUILD07_MCP_SUBPROCESS_FAILED" }
& py -3 scripts/build06_preflight.py
if ($LASTEXITCODE -ne 0) { throw "BUILD07_PREFLIGHT_FAILED" }
Write-Host "BUILD07_OFFLINE_GATE=PASS" -ForegroundColor Green
Write-Host "KIRO_REAL_RUNTIME_GATE=PENDING" -ForegroundColor Yellow
Write-Host "KIRO_HOOK_ACTUAL_TRIGGER=PENDING" -ForegroundColor Yellow
Write-Host "GITHUB_PUBLIC_GATE=PENDING" -ForegroundColor Yellow
Write-Host "DEPLOYMENT_GATE=PENDING" -ForegroundColor Yellow
