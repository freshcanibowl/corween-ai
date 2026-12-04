# Configure only isolated CoAi workspace. No secrets written to repository.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
$py = Get-Command py -ErrorAction Stop
$local = Join-Path $root '.coai-local'
New-Item -ItemType Directory -Path $local -Force | Out-Null
$db = Join-Path $local 'kiro-review.sqlite3'
$configFile = Join-Path $root '.kiro\settings\mcp.json'
$config = Get-Content $configFile -Raw | ConvertFrom-Json
$server = $config.mcpServers.'coai-synthetic-readonly'
if ($null -eq $server) { throw 'MCP_SERVER_NOT_FOUND' }
# Kiro stdio processes must import this workspace even when their working dir differs.
$server.command = $py.Source
$server.args = @('-3','-m','aaf.mcp_server')
$server | Add-Member -NotePropertyName 'env' -NotePropertyValue @{} -Force
$server.env = @{ 'COAI_TRUSTED_DB' = $db; 'PYTHONPATH' = $root }
$config | ConvertTo-Json -Depth 20 | Set-Content $configFile -Encoding UTF8
# Write non-secret local pointer for a second PowerShell session.
@("COAI_WORKSPACE=$root", "COAI_TRUSTED_DB=$db") | Set-Content (Join-Path $local 'workspace-info.txt')
Write-Host 'KIRO_MCP_WORKSPACE_CONFIG=PREPARED_LOCAL_ONLY' -ForegroundColor Green
Write-Host ('COAI_TRUSTED_DB=' + $db)
Write-Host 'Restart/reconnect MCP in real Kiro IDE, then capture actual calls.' -ForegroundColor Yellow
Write-Host 'Reviewer must be started in a separate terminal using the SAME COAI_TRUSTED_DB.'
