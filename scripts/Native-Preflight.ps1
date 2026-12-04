# Local-only Kiro readiness verification; never claims actual Kiro operation.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
py -3 -m unittest discover -s tests -q
if ($LASTEXITCODE -ne 0) { throw 'LOCAL_TESTS_FAILED' }
py -3 scripts/kiro_local_mcp_probe.py
if ($LASTEXITCODE -ne 0) { throw 'LOCAL_MCP_PROBE_FAILED' }
if (-not (Test-Path '.coai-local/native-proof/pre_kiro_baseline.json')) {
  py -3 scripts/native_evidence.py baseline
  if ($LASTEXITCODE -ne 0) { throw 'BASELINE_FAILED' }
} else { Write-Host 'BASELINE_ALREADY_PRESENT=UNCHANGED' }
& (Join-Path $PSScriptRoot 'Prepare-Kiro-Native.ps1')
Write-Host 'COAI_LOCAL_PREP_GATE=PASS' -ForegroundColor Green
Write-Host 'KIRO_SPEC_TO_CODE=PENDING' -ForegroundColor Yellow
Write-Host 'KIRO_HOOK_ACTUAL_TRIGGER=PENDING' -ForegroundColor Yellow
Write-Host 'KIRO_MCP_ACTUAL_CALL=PENDING' -ForegroundColor Yellow
