param([switch]$Publish)
$ErrorActionPreference='Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'GIT_NOT_INSTALLED' }
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'GH_CLI_REQUIRED: https://cli.github.com/' }
$expected = 'freshcanibowl/coai-kiroween-2026'
if (Test-Path '.git') { throw 'EXISTING_GIT_REPOSITORY_REQUIRES_MANUAL_REVIEW' }
$files = Get-ChildItem -Recurse -Force -File | Where-Object { $_.FullName -notmatch '[\\/]\.git[\\/]' }
$blocked = $files | Where-Object { $_.Name -match '^(\.env(\..*)?|id_rsa|id_ed25519|.*\.pem|.*\.p12|.*\.key)$' }
if ($blocked) { $blocked | Select-Object FullName | Format-Table; throw 'SENSITIVE_FILES_DETECTED' }
if (-not (Test-Path 'LICENSE') -or -not (Test-Path '.kiro/settings/mcp.json') -or -not (Test-Path 'site/index.html')) {throw 'RELEASE_FILES_MISSING'}
py -3 -m unittest discover -s tests -q
if ($LASTEXITCODE -ne 0) { throw 'PYTHON_TEST_GATE_FAIL' }
py -3 scripts/build09_release_gate.py
if ($LASTEXITCODE -ne 0) { throw 'RELEASE_PREFLIGHT_FAIL' }
Write-Host 'BUILD11_LOCAL_RELEASE_GATE=PASS' -ForegroundColor Green
if (-not $Publish) { Write-Host 'GITHUB_PUBLISH=PENDING (rerun with -Publish only after reviewing source, license, and prior-work disclosure)'; exit 0 }
gh auth status
if ($LASTEXITCODE -ne 0) {throw 'GH_AUTH_NOT_READY'}
$repoJson = gh repo view $expected --json nameWithOwner --jq '.nameWithOwner' 2>$null
if ($LASTEXITCODE -eq 0) { throw 'REMOTE_REPOSITORY_ALREADY_EXISTS_STOP_FOR_REVIEW' }
Write-Host 'About to publish a NEW PUBLIC repository:' $expected
$ack=Read-Host 'Type exactly PUBLISH NEW PUBLIC COAI to confirm'
if ($ack -cne 'PUBLISH NEW PUBLIC COAI') {throw 'PUBLISH_NOT_CONFIRMED'}
git init
git branch -M main
git add .
git diff --cached --stat
$ack2=Read-Host 'Review staged files. Type COMMIT AND PUSH to continue'
if ($ack2 -cne 'COMMIT AND PUSH') {throw 'COMMIT_NOT_CONFIRMED'}
git commit -m 'build11: independent CoAi Kiroween public release'
if ($LASTEXITCODE -ne 0) {throw 'COMMIT_FAILED'}
gh repo create $expected --public --source . --remote origin --push --disable-wiki
if ($LASTEXITCODE -ne 0) { throw 'REMOTE_CREATE_OR_PUSH_FAILED' }
Write-Host 'GITHUB_PUBLIC_RELEASE=COMPLETE_CHECK_REMOTE' -ForegroundColor Green
Write-Host ('Verify repository: https://github.com/'+$expected)
Write-Host 'Configure Settings > Pages > GitHub Actions, verify workflow success, then open the live URL.'
