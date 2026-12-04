# CorWeen Build03 test-first preflight, actual Kiro work still pending.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
Write-Host '=== GREEN: original regression suite ==='
py -3 -m unittest discover -s tests -q
if ($LASTEXITCODE -ne 0) { throw 'CORWEEN_BASELINE_TESTS_FAILED' }
Write-Host '=== RED EXPECTED BEFORE KIRO: timeline acceptance ==='
py -3 -m unittest discover -s kiro_tasks/acceptance -p 'test_*.py' -v
$acceptanceExit = $LASTEXITCODE
if ($acceptanceExit -eq 0) {
    Write-Host 'ACCEPTANCE_IS_GREEN: check whether Kiro feature was already implemented' -ForegroundColor Yellow
} else {
    Write-Host 'ACCEPTANCE_RED_EXPECTED_BEFORE_KIRO' -ForegroundColor Yellow
}
$baselinePath = '.coai-local/native-proof/pre_kiro_baseline.json'
if (-not (Test-Path $baselinePath)) {
    py -3 scripts/native_evidence.py baseline
    if ($LASTEXITCODE -ne 0) { throw 'KIRO_BASELINE_CAPTURE_FAILED' }
} else { Write-Host 'BASELINE_EXISTS_PRESERVED' }
powershell.exe -NoProfile -ExecutionPolicy Bypass -File '.\scripts\Prepare-Kiro-Native.ps1'
if ($LASTEXITCODE -ne 0) { throw 'KIRO_MCP_WORKSPACE_PREP_FAILED' }
Write-Host 'CORWEEN_BUILD03_PREPARED_LOCAL_ONLY=PASS' -ForegroundColor Green
Write-Host 'KIRO_NATIVE_RUNTIME=PENDING'
Write-Host 'Do NOT publish this local MCP configuration. Restore-Public-MCP.ps1 after your real Kiro run.'
