$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

$python = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -c "import sys; assert sys.version_info >= (3, 10)"
    if ($LASTEXITCODE -eq 0) { $python = 'py' }
}
if (-not $python -and (Get-Command python -ErrorAction SilentlyContinue)) {
    & python -c "import sys; assert sys.version_info >= (3, 10)"
    if ($LASTEXITCODE -eq 0) { $python = 'python' }
}
if (-not $python) { throw 'Python 3.10+ missing. Install Python and try again.' }

Write-Host 'CorWeen AI Judge Test Build — verifying source tests ...' -ForegroundColor Cyan
if ($python -eq 'py') {
    & py -3 -m unittest discover -s tests -q
} else {
    & python -m unittest discover -s tests -q
}
if ($LASTEXITCODE -ne 0) { throw 'Regression test gate failed; refusing to launch.' }

# Generate a unique local DEMO token in memory; never persist it.
$buf = New-Object byte[] 24
$rng = [Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($buf) } finally { $rng.Dispose() }
$env:COAI_DEMO_APPROVER_TOKEN = [Convert]::ToBase64String($buf)
New-Item -ItemType Directory -Force -Path '.coai-local' | Out-Null
$env:COAI_TRUSTED_DB = Join-Path (Get-Location).Path '.coai-local\judge-test-build.sqlite3'
$env:COAI_REVIEWER_PORT = '8766'
Write-Host ''
Write-Host 'LOCAL SYNTHETIC DEMO ONLY — NO PRODUCTION DATA' -ForegroundColor Yellow
Write-Host 'Open this URL in a browser: http://127.0.0.1:8766/lab' -ForegroundColor Green
Write-Host ('One-session DEMO approval token: ' + $env:COAI_DEMO_APPROVER_TOKEN) -ForegroundColor Yellow
Write-Host 'Copy this token into the Reviewer approval form. It is NOT verified human identity.'
Write-Host 'Token is not saved to disk. Keep this terminal open; Ctrl+C to stop.'
Write-Host 'Do not share the token, expose port 8766 or publish the local SQLite DB.'
try {
    if ($python -eq 'py') { & py -3 -m aaf.reviewer }
    else { & python -m aaf.reviewer }
} finally {
    Remove-Item Env:\COAI_DEMO_APPROVER_TOKEN -ErrorAction SilentlyContinue
    Remove-Item Env:\COAI_TRUSTED_DB -ErrorAction SilentlyContinue
    Remove-Item Env:\COAI_REVIEWER_PORT -ErrorAction SilentlyContinue
}
