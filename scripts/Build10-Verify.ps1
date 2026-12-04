$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'BUILD10_TESTS_FAILED' }
py -3 scripts/build07_mcp_stdio_smoke.py
if ($LASTEXITCODE -ne 0) { throw 'BUILD10_MCP_SUBPROCESS_FAILED' }
py -3 scripts/build09_release_gate.py
if ($LASTEXITCODE -ne 0) { throw 'BUILD10_RELEASE_PREFLIGHT_FAILED' }
py -3 scripts/build10_submission_gate.py
if ($LASTEXITCODE -eq 0) {
    Write-Host 'BUILD10_SUBMISSION_GATE=GO' -ForegroundColor Green
} else {
    Write-Host 'BUILD10_SUBMISSION_GATE=NO_GO' -ForegroundColor Yellow
}
Write-Host 'BUILD10_OFFLINE_VERIFICATION_COMPLETE' -ForegroundColor Green
