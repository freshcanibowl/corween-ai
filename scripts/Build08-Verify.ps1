$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'BUILD08_UNIT_TESTS_FAILED' }
py -3 scripts/build07_mcp_stdio_smoke.py
if ($LASTEXITCODE -ne 0) { throw 'BUILD08_MCP_TEST_FAILED' }
py -3 scripts/build08_gate.py
if ($LASTEXITCODE -ne 0) { throw 'BUILD08_STATIC_GATE_FAILED' }
Write-Host 'BUILD08_LOCAL_GATE=PASS' -ForegroundColor Green
Write-Host 'KIRO_RUNTIME_GATE=PENDING'
Write-Host 'GITHUB_REMOTE_GATE=PENDING'
Write-Host 'PAGES_DEPLOY_GATE=PENDING'
