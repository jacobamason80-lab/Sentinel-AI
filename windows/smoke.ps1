$ErrorActionPreference = "Stop"
if ($env:GITHUB_ACTIONS -ne "true" -or $env:RUNNER_ENVIRONMENT -ne "github-hosted") { throw "Use disposable GitHub-hosted runner only" }
$base = "http://127.0.0.1:8765"
$dir = "$env:LOCALAPPDATA\Programs\SentinelAI"
$data = "$env:LOCALAPPDATA\SentinelAI"
if ((Test-Path $data) -or (Test-Path $dir)) { throw "Expected a fresh machine" }
if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { throw "Port busy" }
$baseline = Join-Path $env:RUNNER_TEMP "sentinel-baseline"
$priorSetup = Join-Path $baseline "dist\SentinelAI-Preview.exe"
$priorHash = (Get-FileHash $priorSetup).Hash
$versionKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\SentinelAI.LocalDashboard_is1"
if (Test-Path $versionKey) { throw "Existing installation record" }
$programs = [Environment]::GetFolderPath([Environment+SpecialFolder]::Programs)
if (!$programs) { throw "Start menu unavailable" }
$menu = Join-Path $programs "Sentinel AI"
if (Test-Path $menu) { throw "Existing Start menu folder" }
function Test-Shortcuts {
    $shell = New-Object -ComObject WScript.Shell
    $browserFlag = if ((Get-ItemPropertyValue -Path $versionKey -Name DisplayVersion) -eq "1.0.0-rc1") { "--open-browser" } else { "" }
    $entries = @{"Synthetic demo" = $browserFlag; "Local monitoring" = ("--live " + $browserFlag).Trim()}
    foreach ($name in $entries.Keys) {
        $file = Join-Path $menu "$name.lnk"
        if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing Start menu shortcut" }
        $link = $shell.CreateShortcut($file)
        if ($link.TargetPath -ne "$dir\SentinelAI.exe" -or $link.Arguments -cne $entries[$name]) {
            throw "Wrong Start menu target or monitoring mode"
        }
    }
}
function Install-Preview($setup, $version) {
    $result = Start-Process $setup -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -Wait -PassThru
    if ($result.ExitCode) { throw "Setup failed" }
    if ((Get-ItemPropertyValue -Path $versionKey -Name DisplayVersion) -ne $version) { throw "Wrong installed version" }
}
function Test-InstalledPreview {
    param([string]$Measurement)
    Test-Shortcuts
    python verify_preview.py files
    if ($LASTEXITCODE) { throw "Installed payload mismatch" }
    if ($Measurement) {
        # Only candidate builds. Use a synthetic-mode flag even on regression.
        $invalid = Start-Process "$dir\SentinelAI.exe" -ArgumentList "--oll" -WorkingDirectory $dir -PassThru
        try {
            if (!$invalid.WaitForExit(20000) -or $invalid.ExitCode -ne 2) {
                throw "Expected shortened option to fail during argument parsing"
            }
        } finally {
            if (!$invalid.HasExited) { $invalid.Kill(); $invalid.WaitForExit() }
            $invalid.Dispose()
        }
    }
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
        if ($Measurement) {
            # Launch only the synthetic demo. A second copy must fail without
            # taking over the listener or disturbing the original process.
            $info = [System.Diagnostics.ProcessStartInfo]::new()
            $info.FileName = "$dir\SentinelAI.exe"
            $info.WorkingDirectory = $dir
            $info.Arguments = "--open-browser"
            $info.UseShellExecute = $false
            $info.RedirectStandardInput = $true
            $info.RedirectStandardOutput = $true
            $duplicate = [System.Diagnostics.Process]::Start($info)
            try {
                $outputTask = $duplicate.StandardOutput.ReadToEndAsync()
                if (!$duplicate.WaitForExit(20000)) { throw "Duplicate startup timed out" }
                if ($duplicate.ExitCode -ne 3) { throw "Expected Uvicorn startup failure" }
                if (!$outputTask.Wait(5000)) { throw "Console output timed out" }
                $message = $outputTask.Result
                if (!$message.Contains("Sentinel could not start") -or !$message.Contains("port 8765") -or
                    !$message.Contains("Ctrl+C") -or $message.Contains("Dashboard:") -or
                    $message.Contains("Press Enter")) { throw "Unexpected duplicate launch guidance" }
                Write-Output "Installed duplicate launch guidance and redirected exit passed"
            } finally {
                if (!$duplicate.HasExited) { $duplicate.Kill(); $duplicate.WaitForExit() }
                $duplicate.Dispose()
            }
            $listeners = @(Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 8765 -State Listen)
            if ($process.HasExited -or $listeners.Count -ne 1 -or $listeners[0].OwningProcess -ne $process.Id) {
                throw "Original dashboard lost its listener"
            }
            # The measurements below also require fresh demo reads and PDF exports.
            $phase = if ($Measurement -eq "dist/performance-clean.json") { "clean" } else { "upgrade" }
            python check_performance.py $process.Id $Measurement $phase $installerHash
            if ($LASTEXITCODE) { throw "Performance evidence failed" }
        }
        if ($Measurement) { python check_ui.py --contrast } else { python check_ui.py }
        if ($LASTEXITCODE) { throw "Browser checks failed" }
    } finally { if (!$process.HasExited) { $process.Kill(); $process.WaitForExit() } }
}
function Test-PreservedHistory {
    python verify_preview.py verify --expected $before
    if ($LASTEXITCODE) { throw "History check failed" }
}
$installerHash = (Get-FileHash "dist\SentinelAI-Preview.exe").Hash
$candidate = (Resolve-Path "dist/SentinelAI-Preview.exe").Path
Install-Preview $candidate "1.0.0-rc1"
Test-InstalledPreview "dist/performance-clean.json"
choco install nsis --version=3.11 --allow-downgrade -y --no-progress
if ($LASTEXITCODE) { throw "SOL compiler unavailable" }
& "$PSScriptRoot\shortcut.ps1"
# Limit the multi-GB download to installer or integration changes and manual QA runs.
$changed = git diff --name-only HEAD^ HEAD -- check_real_model.py windows/setup.iss
if ($LASTEXITCODE) { throw "Could not determine integration test changes" }
if ($changed -or $env:GITHUB_EVENT_NAME -eq "workflow_dispatch") {
    python check_real_model.py
    if ($LASTEXITCODE) { throw "Real local model validation incomplete" }
}
python check_model_ui.py
if ($LASTEXITCODE) { throw "Synthetic model recovery failed" }
if (Test-Path "$data\history.sqlite") { throw "Demo opened live storage" }
$clean = Start-Process "$dir\unins000.exe" -ArgumentList "/VERYSILENT /NORESTART" -PassThru -Wait
if ($clean.ExitCode -or (Test-Path $menu) -or (Test-Path $versionKey) -or (Test-Path $dir) -or (Test-Path $data)) {
    throw "Clean demo did not uninstall fully"
}
Install-Preview $priorSetup "0.1.0"
Push-Location $baseline
try {
    Test-InstalledPreview
    python verify_preview.py seed
    if ($LASTEXITCODE) { throw "Baseline fixture failed" }
} finally { Pop-Location }
if ((Get-FileHash $priorSetup).Hash -ne $priorHash) { throw "Baseline changed" }

$before = (Get-FileHash "$data\history.sqlite").Hash
Install-Preview $candidate "1.0.0-rc1"
Test-PreservedHistory
Test-InstalledPreview "dist/performance-upgrade.json"
Test-PreservedHistory
Install-Preview $candidate "1.0.0-rc1"
Test-PreservedHistory
Test-InstalledPreview
Test-PreservedHistory

# Only the disposable runner's newly installed test copy. Keep the original
# outside the installation and artifact folders until the runner is discarded.
$installedExe = Join-Path $dir "SentinelAI.exe"
$heldExe = Join-Path $env:RUNNER_TEMP "SentinelAI-repair-original.bin"
if (Test-Path -LiteralPath $heldExe) { throw "Repair fixture already exists" }
$expectedExe = (Get-FileHash -LiteralPath "dist\SentinelAI\SentinelAI.exe").Hash
if ((Get-FileHash -LiteralPath $installedExe).Hash -ne $expectedExe) { throw "Unexpected repair baseline" }
if ((Get-FileHash -LiteralPath $candidate).Hash -ne $installerHash) { throw "Installer changed before repair" }
Move-Item -LiteralPath $installedExe -Destination $heldExe
if (Test-Path -LiteralPath $installedExe) { throw "Missing executable condition not established" }
if ((Get-FileHash -LiteralPath $heldExe).Hash -ne $expectedExe) { throw "Repair fixture mismatch" }
Test-PreservedHistory
Install-Preview $candidate "1.0.0-rc1"
if ((Get-FileHash -LiteralPath $installedExe).Hash -ne $expectedExe) { throw "Executable repair failed" }
Test-PreservedHistory
Test-InstalledPreview
Test-PreservedHistory
Write-Output "Missing executable restored, installed demo and synthetic history checks passed"

$result = Start-Process "$dir\unins000.exe" -ArgumentList "/VERYSILENT /NORESTART" -PassThru -Wait
if ($result.ExitCode -or (Test-Path $menu) -or (Test-Path $versionKey) -or (Test-Path $dir) -or (Get-FileHash "$data\history.sqlite").Hash -ne $before) { throw "Uninstall check failed" }

Test-PreservedHistory
python verify_preview.py record --expected $installerHash --baseline $priorSetup --prior-hash $priorHash
if ($LASTEXITCODE) { throw "Evidence verification failed" }
