$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
Write-Host '=== CorWeen AI Build 05: regression ==='
py -3 -m unittest discover -s tests -q
if ($LASTEXITCODE -ne 0) { throw 'CORWEEN_REGRESSION_FAILED' }
Write-Host '=== Independent Kiro acceptance (expected RED until real Kiro implementation) ==='
py -3 -m unittest discover -s kiro_tasks/acceptance -q
$acceptanceCode=$LASTEXITCODE
if ($acceptanceCode -eq 0) {
  Write-Host 'CORWEEN_ACCEPTANCE=GREEN_REQUIRES_KIRO_EVIDENCE_REVIEW'
} else {
  Write-Host 'CORWEEN_ACCEPTANCE=RED_PENDING_KIRO'
}
Write-Host '=== Official eligibility and release check ==='
py -3 scripts/corween_eligibility_audit.py
$eligibilityCode=$LASTEXITCODE
if ($eligibilityCode -eq 0) {
  Write-Host 'CORWEEN_PUBLICATION=READY_FOR_MANUAL_REVIEW'
} else {
  Write-Host 'CORWEEN_PUBLICATION=NO_GO_SOURCE_OR_SAFETY_GAPS'
}
Write-Host 'KIRO_NATIVE_EXECUTION=PENDING_UNLESS_INDEPENDENTLY_VERIFIED'
Write-Host 'DEVPOST_SUBMISSION=NO_GO'
