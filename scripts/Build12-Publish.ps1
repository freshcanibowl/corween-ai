param([switch]$Publish)
$ErrorActionPreference='Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
$expected='freshcanibowl'
$repo='freshcanibowl/coai-kiroween-2026'
function Require-Tool([string]$name) { if (-not (Get-Command $name -ErrorAction SilentlyContinue)) { throw "TOOL_MISSING_$name" } }
Require-Tool git
Require-Tool py
if (Test-Path '.git') { throw 'EXISTING_GIT_HISTORY_REQUIRES_REVIEW' }
py -3 -m unittest discover -s tests -q
if ($LASTEXITCODE -ne 0) {throw 'UNIT_TEST_GATE_FAILED'}
py -3 scripts/build12_public_preflight.py
if ($LASTEXITCODE -ne 0) {throw 'PUBLIC_PREFLIGHT_FAILED'}
Write-Host 'BUILD12_LOCAL_GATE=PASS' -ForegroundColor Green
Write-Host 'Review LICENSE and docs/BUILD12_RELEASE.md before publication.'
if (-not $Publish) {Write-Host 'REMOTE_PUBLISH=PENDING (dry run only)'; exit 0}
Require-Tool gh
$login = (& gh api user --jq '.login' 2>$null)
if ($LASTEXITCODE -ne 0 -or $login.Trim() -cne $expected) {throw "WRONG_GITHUB_ACCOUNT_OR_UNAUTHENTICATED: expected $expected"}
# gh repo view emits an expected GraphQL error for a nonexistent repository.
# Invoke it as a separate process so PowerShell cannot turn stderr into
# a terminating NativeCommandError before the exit code is examined.
$ghExe = (Get-Command gh -ErrorAction Stop).Source
$outFile = Join-Path $env:TEMP ('coai-gh-out-' + [guid]::NewGuid().ToString('N') + '.txt')
$errFile = Join-Path $env:TEMP ('coai-gh-err-' + [guid]::NewGuid().ToString('N') + '.txt')
try {
    $probe = Start-Process -FilePath $ghExe `
        -ArgumentList @('repo','view',$repo,'--json','nameWithOwner') `
        -NoNewWindow -Wait -PassThru -RedirectStandardOutput $outFile `
        -RedirectStandardError $errFile
    $stderrText = Get-Content $errFile -Raw -ErrorAction SilentlyContinue
    if ($probe.ExitCode -eq 0) {
        throw 'TARGET_REPOSITORY_EXISTS_STOP_AND_REVIEW'
    }
    if ($stderrText -notmatch 'Could not resolve to a Repository|HTTP 404|Not Found') {
        throw "GITHUB_REPOSITORY_LOOKUP_FAILED: $stderrText"
    }
    Write-Host 'TARGET_REPOSITORY_NOT_FOUND=CONFIRMED_BY_GH' -ForegroundColor Yellow
}
finally {
    Remove-Item $outFile,$errFile -ErrorAction SilentlyContinue
}
$confirm=Read-Host 'Type exactly CREATE PUBLIC COAI to publish under freshcanibowl'
if ($confirm -cne 'CREATE PUBLIC COAI') {throw 'USER_DID_NOT_CONFIRM'}
git init
if ($LASTEXITCODE -ne 0) {throw 'GIT_INIT_FAILED'}
git branch -M main
git add --all
git diff --cached --stat
$confirm2=Read-Host 'Review complete staged files. Type PUSH PUBLIC SOURCE to proceed'
if ($confirm2 -cne 'PUSH PUBLIC SOURCE') {throw 'USER_DID_NOT_CONFIRM_STAGE'}
git commit -m 'build12: CoAi Kiroween independent public release'
if ($LASTEXITCODE -ne 0) {throw 'COMMIT_FAILED'}
& gh repo create $repo --public --source . --remote origin --push --disable-wiki
if ($LASTEXITCODE -ne 0) {throw 'GH_CREATE_OR_PUSH_FAILED'}
Write-Host 'REMOTE_PUBLISH=ATTEMPTED; verify independently:'
Write-Host "https://github.com/$repo"
