param([switch]$StartServer)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
if (-not (Test-Path '.kiro/steering/security.md')) { throw 'MISSING_KIRO_STEERING' }
if (-not (Test-Path '.kiro/specs/approval-workflow/requirements.md')) { throw 'MISSING_KIRO_SPEC' }
if (-not (Test-Path 'LICENSE')) { throw 'MISSING_LICENSE' }
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) { & py -3 -m unittest discover -s tests -v }
else { & python -m unittest discover -s tests -v }
if ($LASTEXITCODE -ne 0) { throw 'BUILD01_TEST_FAILED' }
Write-Host 'BUILD01_LOCAL_TEST_GATE=PASS' -ForegroundColor Green
Write-Host 'Kiro real-use, GitHub, security, deployment and submission gates remain UNVERIFIED' -ForegroundColor Yellow
if ($StartServer) {
    if ($py) { & py -3 -m aaf.server } else { & python -m aaf.server }
}
