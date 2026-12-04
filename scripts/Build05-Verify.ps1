$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'COAI_BUILD05_TEST_FAILED' }
Write-Host 'BUILD05_OFFLINE_GATE=PASS' -ForegroundColor Green
Write-Host 'KIRO_REAL_RUNTIME_GATE=PENDING' -ForegroundColor Yellow
