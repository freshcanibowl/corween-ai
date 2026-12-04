$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'COAI_JUDGE_TESTS_FAILED' }
py -3 -m scripts.judge_before_after
if ($LASTEXITCODE -ne 0) { throw 'COAI_JUDGE_SCENARIO_FAILED' }
Write-Host 'COAI_JUDGE_LOCAL_GATE=PASS' -ForegroundColor Green
Write-Host 'KIRO_REAL_RUNTIME_GATE=PENDING' -ForegroundColor Yellow
Write-Host 'PUBLIC_DEPLOYMENT_GATE=PENDING' -ForegroundColor Yellow
