$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw 'Python launcher py not found. Install Python 3.10+ or run python -m aaf.reviewer manually.'
}
New-Item -ItemType Directory -Force -Path '.coai-local' | Out-Null
$env:COAI_TRUSTED_DB = (Join-Path (Get-Location).Path '.coai-local\corween-judge-lab.sqlite3')
$env:COAI_REVIEWER_PORT = '8766'
$secret = Read-Host 'Local DEMO reviewer secret (not a real identity, no production data)' -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
try {
    $env:COAI_DEMO_APPROVER_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
}
if ([string]::IsNullOrWhiteSpace($env:COAI_DEMO_APPROVER_TOKEN)) {
    throw 'A non-empty local DEMO token is required.'
}
Write-Host 'LOCAL SANDBOX ONLY — http://127.0.0.1:8766/lab' -ForegroundColor Cyan
Write-Host 'No production access. Do not expose this local reviewer to the public Internet.'
try {
    py -3 -m aaf.reviewer
} finally {
    Remove-Item Env:\COAI_DEMO_APPROVER_TOKEN -ErrorAction SilentlyContinue
}
