$ErrorActionPreference = "Stop"
if ($env:GITHUB_ACTIONS -ne "true" -or $env:RUNNER_ENVIRONMENT -ne "github-hosted") { throw "Use disposable GitHub-hosted runner only" }
$base = "http://127.0.0.1:8765"
$dir = "$env:LOCALAPPDATA\Programs\SentinelAI"
$data = "$env:LOCALAPPDATA\SentinelAI"
if ((Test-Path $data) -or (Test-Path $dir)) { throw "Expected a fresh machine" }
if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { throw "Port busy" }
function Install-Preview {
    $result = Start-Process "dist\SentinelAI-Preview.exe" -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -Wait -PassThru
    if ($result.ExitCode) { throw "Setup failed" }
}
function Test-InstalledPreview {
    python verify_preview.py files
    if ($LASTEXITCODE) { throw "Installed payload mismatch" }
    $originalPath = $env:Path
    try {
        $env:Path = "$env:SystemRoot\System32;$env:SystemRoot"
        $process = Start-Process "$dir\SentinelAI.exe" -WorkingDirectory $dir -PassThru
    } finally { $env:Path = $originalPath }
    try {
        $ready = $false
        foreach ($n in 1..45) {
            if ($process.HasExited) { throw "Startup failed" }
            try {
                $sample = Invoke-RestMethod "$base/snapshot" -TimeoutSec 2
                if ($sample.demo -and $sample.failed -eq 11) { $ready = $true; break }
            } catch { }
            Start-Sleep 1
        }
        if (!$ready) { throw "Demo unavailable" }
        $owner = (Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 8765 -State Listen).OwningProcess
        if ($owner -ne $process.Id) { throw "Unexpected server process" }
        python check_ui.py
        if ($LASTEXITCODE) { throw "Browser checks failed" }
    } finally { if (!$process.HasExited) { $process.Kill(); $process.WaitForExit() } }
}
function Test-PreservedHistory {
    python verify_preview.py verify --expected $before
    if ($LASTEXITCODE) { throw "History check failed" }
}
$installerHash = (Get-FileHash "dist\SentinelAI-Preview.exe").Hash
Install-Preview
Test-InstalledPreview
if (Test-Path "$data\history.sqlite") { throw "Demo opened live storage" }
python verify_preview.py seed
if ($LASTEXITCODE) { throw "Could not create isolated fixture" }
$before = (Get-FileHash "$data\history.sqlite").Hash
Install-Preview
Test-PreservedHistory
Test-InstalledPreview
Test-PreservedHistory
$result = Start-Process "$dir\unins000.exe" -ArgumentList "/VERYSILENT /NORESTART" -PassThru -Wait
if ($result.ExitCode -or (Test-Path "$dir\SentinelAI.exe") -or (Get-FileHash "$data\history.sqlite").Hash -ne $before) { throw "Uninstall check failed" }

Test-PreservedHistory
python verify_preview.py record --expected $installerHash
if ($LASTEXITCODE) { throw "Evidence verification failed" }
