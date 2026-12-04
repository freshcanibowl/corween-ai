$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
if (-not (Test-Path 'web/index.html') -or -not (Test-Path '.kiro/specs/agent-studio/requirements.md')) { throw 'BUILD04_FILES_MISSING' }
if (Get-Command py -ErrorAction SilentlyContinue) { & py -3 -m unittest discover -s tests -v } else { & python -m unittest discover -s tests -v }
if ($LASTEXITCODE -ne 0) { throw 'BUILD04_TEST_GATE_FAILED' }
Write-Host 'BUILD04_OFFLINE_GATE=PASS' -ForegroundColor Green
Write-Host 'KIRO_RUNTIME_VERIFICATION=PENDING' -ForegroundColor Yellow
Write-Host 'PUBLIC_DEPLOYMENT=NOT_PERFORMED' -ForegroundColor Yellow
