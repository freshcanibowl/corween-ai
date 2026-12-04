# Restore a portable, non-secret Kiro MCP configuration before publishing.
# Invoke ONLY after recording Kiro session evidence; restoring disconnects the local DB.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
$configFile = Join-Path $root '.kiro\settings\mcp.json'
if (-not (Test-Path $configFile)) { throw 'MCP_CONFIG_MISSING' }
$settings = Get-Content $configFile -Raw | ConvertFrom-Json
if ($null -eq $settings.mcpServers.'coai-synthetic-readonly') {throw 'COAI_MCP_SERVER_MISSING'}
# Stop on unknown servers: do not silently remove user configuration.
$serverNames = @($settings.mcpServers.PSObject.Properties.Name)
if ($serverNames.Count -ne 1 -or $serverNames[0] -ne 'coai-synthetic-readonly') {
    throw 'UNKNOWN_MCP_SERVERS_REQUIRES_MANUAL_REVIEW'
}
$server=$settings.mcpServers.'coai-synthetic-readonly'
$server.command='python'
$server.args=@('-m','aaf.mcp_server')
$server.PSObject.Properties.Remove('env')
# Fail closed on automatic approval of sensitive tool calls.
$server.autoApprove=@()
$server.disabled=$false
$server.disabledTools=@()
$settings | ConvertTo-Json -Depth 20 | Set-Content -Encoding utf8 $configFile
py -3 scripts/check_kiro_public_config.py
if ($LASTEXITCODE -ne 0) {throw 'PUBLIC_CONFIG_VALIDATION_FAILED'}
Write-Host 'COAI_PUBLIC_MCP_CONFIG_RESTORED=PASS' -ForegroundColor Green
Write-Host 'WARNING: This restores portable settings; re-run Prepare-Kiro-Native.ps1 before the next local Kiro session.' -ForegroundColor Yellow
