$ErrorActionPreference='Stop'
Set-Location (Join-Path $PSScriptRoot '..')
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'P0_TEST_GATE_FAIL' }
py -3 scripts/build07_mcp_stdio_smoke.py
if ($LASTEXITCODE -ne 0) { throw 'P0_MCP_GATE_FAIL' }
Write-Host 'COAI_P0_LOCAL_GATE=PASS' -ForegroundColor Green
Write-Host 'KIRO_REAL_RUNTIME_GATE=PENDING'
Write-Host 'GITHUB_PUBLIC_SOURCE_GATE=PENDING'
Write-Host 'PUBLIC_INTEGRATED_DEMO_GATE=PENDING'
Write-Host 'DEVPOST_SUBMISSION_GATE=NO_GO'
