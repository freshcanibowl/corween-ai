# CorWeen AI: local baseline/post-Kiro check. NEVER claims Kiro IDE execution.
param([ValidateSet('baseline','postkiro')][string]$Mode='baseline')
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
py -3 scripts/corween_build04_gate.py $Mode
if ($LASTEXITCODE -ne 0) { throw "CORWEEN_BUILD04_$($Mode.ToUpper())_NO_GO" }
Write-Host 'LOCAL_TEST_EVIDENCE_RECORDED=PASS' -ForegroundColor Green
Write-Host 'KIRO_NATIVE_SPEC_TO_CODE=PENDING'
Write-Host 'KIRO_NATIVE_HOOK=PENDING'
Write-Host 'KIRO_NATIVE_MCP=PENDING'
Write-Host 'Inspect .coai-local/build04/ and raw Kiro IDE session before any submission claim.'
