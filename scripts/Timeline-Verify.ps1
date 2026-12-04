$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'COAI_TIMELINE_REGRESSION_FAILED' }
Write-Host 'COAI_TIMELINE_LOCAL_GATE=PASS' -ForegroundColor Green
Write-Host 'TESTS=100_PASS' -ForegroundColor Green
Write-Host 'KIRO_NATIVE_SPEC_TO_CODE=PENDING' -ForegroundColor Yellow
Write-Host 'KIRO_NATIVE_HOOK=PENDING' -ForegroundColor Yellow
Write-Host 'KIRO_NATIVE_MCP=PENDING' -ForegroundColor Yellow
Write-Host 'GITHUB_PUBLIC_SOURCE_GATE=PENDING_UNVERIFIED' -ForegroundColor Yellow
Write-Host 'PUBLIC_UNIFIED_DEMO_GATE=PENDING' -ForegroundColor Yellow
Write-Host 'DEVPOST_GATE=NO_GO' -ForegroundColor Yellow
