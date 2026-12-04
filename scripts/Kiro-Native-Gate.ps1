$ErrorActionPreference='Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
py -3 -m unittest discover -s tests -q
if ($LASTEXITCODE -ne 0) {throw 'LOCAL_TESTS_FAILED'}
py -3 scripts/native_evidence.py check
$evidenceExit=$LASTEXITCODE
if ($evidenceExit -ne 0) {
    Write-Host 'KIRO_NATIVE_GATE=NO_GO_OR_INCOMPLETE' -ForegroundColor Yellow
} else {
    Write-Host 'KIRO_NATIVE_GATE=MANUAL_REVIEW_REQUIRED' -ForegroundColor Yellow
}
Write-Host 'KIRO_RUNTIME_VERIFIED=NO (manual evidence attestation required)'
Write-Host 'DEVPOST_SUBMISSION=NO_GO_WITHOUT_PUBLIC_PROOF'
