$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
if (!(Test-Path ".kiro/steering/tech.md") -or !(Test-Path ".kiro/specs/kiro-native-integration/requirements.md")) { throw "KIRO_SOURCE_FILES_MISSING" }
if (!(Test-Path ".kiro/hooks/run-tests.json")) { throw "KIRO_HOOK_FILE_MISSING" }
Get-Content ".kiro/hooks/run-tests.json" -Raw | ConvertFrom-Json | Out-Null
if (Get-Command py -ErrorAction SilentlyContinue) { & py -3 -m unittest discover -s tests -v } else { & python -m unittest discover -s tests -v }
if ($LASTEXITCODE -ne 0) { throw "BUILD03_TESTS_FAILED" }
Write-Host "BUILD03_OFFLINE_GATE=PASS" -ForegroundColor Green
Write-Host "KIRO_RUNTIME_VERIFICATION=PENDING" -ForegroundColor Yellow
