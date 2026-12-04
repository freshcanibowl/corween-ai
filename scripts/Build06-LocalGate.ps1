$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
Write-Host "COAI_BUILD06_OFFLINE_GATE_STARTED"
& py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "UNIT_TEST_GATE_FAILED" }
& py -3 scripts/build06_preflight.py
if ($LASTEXITCODE -ne 0) { throw "PREFLIGHT_FAILED" }
Write-Host "BUILD06_OFFLINE_GATE=PASS" -ForegroundColor Green
Write-Host "KIRO_REAL_RUNTIME_GATE=PENDING" -ForegroundColor Yellow
Write-Host "GITHUB_PUBLIC_GATE=PENDING" -ForegroundColor Yellow
Write-Host "DEPLOYMENT_GATE=PENDING" -ForegroundColor Yellow
