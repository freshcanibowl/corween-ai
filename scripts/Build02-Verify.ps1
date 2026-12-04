$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
$cmd = Get-Command py -ErrorAction SilentlyContinue
if ($cmd) { & py -3 -m unittest discover -s tests -v }
else { & python -m unittest discover -s tests -v }
if ($LASTEXITCODE -ne 0) { throw "BUILD02_TEST_FAILED" }
Write-Host "BUILD02_LOCAL_GATE=PASS" -ForegroundColor Green
