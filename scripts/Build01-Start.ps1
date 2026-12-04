$ErrorActionPreference = 'Stop'
$repo = Join-Path $env:USERPROFILE 'Downloadsbsolute-agent-foundry-kiroween-2026'
if (Test-Path $repo) { throw "DESTINATION_EXISTS: $repo. Refusing to overwrite." }
New-Item -ItemType Directory -Path $repo -Force | Out-Null
Write-Host 'Copy the extracted scaffold contents into the newly created directory before running Build01-Verify.ps1.'
