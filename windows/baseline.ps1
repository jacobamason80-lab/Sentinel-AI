# Build only the pinned, reviewed 0.1.0 source in a disposable directory.
$ErrorActionPreference = "Stop"
if ($env:GITHUB_ACTIONS -ne "true" -or $env:RUNNER_ENVIRONMENT -ne "github-hosted") { throw "Hosted runner required" }
$revision = "4134a6b2fa167581c074415cc8ee4eec27d9ffdc"
$root = Join-Path $env:RUNNER_TEMP "sentinel-baseline"
$archive = "$root.zip"
if ((Test-Path $root) -or (Test-Path $archive)) { throw "Baseline directory in use" }
git merge-base --is-ancestor $revision HEAD
if ($LASTEXITCODE) { throw "Missing pinned baseline in source history" }
git archive --format=zip --output=$archive $revision
if ($LASTEXITCODE) { throw "Cannot export baseline" }
Expand-Archive -LiteralPath $archive -DestinationPath $root
if ((Compare-Object (Get-Content requirements.txt) (Get-Content "$root\requirements.txt"))) {
    throw "Baseline requires a separate dependency environment"
}
Push-Location $root
try {
    & ./windows/build.ps1
    if ($LASTEXITCODE) { throw "Baseline build failed" }
} finally { Pop-Location }
