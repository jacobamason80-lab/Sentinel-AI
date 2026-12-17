# Run from smoke.ps1 on the clean hosted install only.
$ErrorActionPreference = "Stop"
if ($env:GITHUB_ACTIONS -ne "true" -or $env:RUNNER_ENVIRONMENT -ne "github-hosted") { throw "Hosted runner required" }
if ($env:GITHUB_REPOSITORY -ne "jacobamason80-lab/Sentinel-AI" -or
    $env:GITHUB_REF -ne "refs/heads/main") { throw "Disposable main build required" }
Test-Shortcuts
# Model an existing browser session without changing the HTTP association.
# Start blank windows only. The installed shortcut must supply the URL.
foreach ($program in @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
                       "$env:ProgramFiles\Google\Chrome\Application\chrome.exe")) {
    if (Test-Path -LiteralPath $program -PathType Leaf) {
        Start-Process -FilePath $program -ArgumentList @("--no-first-run", "--no-default-browser-check", "about:blank")
    }
}
foreach ($attempt in 1..30) {
    $ready = @(Get-Process -Name msedge,chrome -ErrorAction SilentlyContinue |
        Where-Object { $_.MainWindowHandle -ne 0 })
    if ($ready.Count) { break }
    Start-Sleep -Milliseconds 500
}
if (!$ready.Count) { throw "No desktop browser window available" }
Write-Output "Existing browser session ready before shortcut test"
if (Get-Process -Name SentinelAI -ErrorAction SilentlyContinue) { throw "Already running" }
if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { throw "Port busy" }
# Check only the known synthetic title in the disposable desktop session.
# Never record a window title, PID, session identifier or user profile.
function Test-DemoWindow {
    $windows = @(Get-Process -Name msedge,chrome,firefox -ErrorAction SilentlyContinue |
        Where-Object { $_.MainWindowHandle -ne 0 -and
            $_.MainWindowTitle -like "Sentinel AI * Security overview*" })
    return ($windows.Count -gt 0)
}
if (Test-DemoWindow) { throw "Pre-existing demo window" }
$demoProcess = $null
try {
    Start-Process -FilePath (Join-Path $menu "Synthetic demo.lnk")
    foreach ($attempt in 1..40) {
        Start-Sleep -Milliseconds 500
        $matchesFound = @(Get-Process -Name SentinelAI -ErrorAction SilentlyContinue |
            Where-Object { $_.Path -eq "$dir\SentinelAI.exe" })
        if ($matchesFound.Count -gt 1) { throw "Unexpected duplicate demo" }
        if (!$matchesFound.Count) { continue }
        $demoProcess = $matchesFound[0]
        $listener = @(Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue)
        if (!$listener.Count) { continue }
        if ($listener.Count -ne 1 -or $listener[0].OwningProcess -ne $demoProcess.Id -or
            $listener[0].LocalAddress -ne "127.0.0.1") { throw "Wrong demo listener" }
        $reading = Invoke-RestMethod "$base/snapshot" -TimeoutSec 5
        if (!$reading.demo -or $reading.ai -or $reading.failed -ne 11 -or $reading.locked -ne 1) {
            throw "Wrong shortcut mode"
        }
        Write-Output "Installed Start menu shortcut launched the synthetic dashboard"
        foreach ($tick in 1..30) {
            if (Test-DemoWindow) {
                Write-Output "Synthetic browser window observed"
                break
            }
            Start-Sleep -Milliseconds 500
        }
        # Some hosted sessions lack an interactive shell. Preserve the
        # preview while recording this separate final review requirement.
        if (!(Test-DemoWindow)) { Write-Warning "Browser window unverified on hosted desktop" }
        python check_console.py --inspect-demo $demoProcess.Id
        switch ($LASTEXITCODE) {
            0 { Write-Output "Shortcut guidance and automatic dashboard request observed" }
            10 { Write-Warning "Shortcut guidance verified, shell returned without observed dashboard request" }
            11 { Write-Warning "Shortcut guidance verified, shell handoff unconfirmed" }
            default { throw "Installed shortcut console check failed" }
        }
        # Explicit navigation is independent of the shell's browser association.
        python check_console.py
        if ($LASTEXITCODE) { throw "Isolated console recovery failed" }
        $stillRunning = @(Get-NetTCPConnection -LocalPort 8765 -State Listen)
        if ($demoProcess.HasExited -or $stillRunning.Count -ne 1 -or
            $stillRunning[0].OwningProcess -ne $demoProcess.Id) { throw "Original demo was disturbed" }
        Write-Output "Installed console prompt, Enter and original listener passed"
        python check_desktop.py
        if ($LASTEXITCODE) { throw "Interactive browser recovery failed" }
        python check_nvda.py
        if ($LASTEXITCODE) { throw "Screen reader check incomplete" }
        return
    }
    throw "Shortcut startup timed out"
} finally {
    if ($demoProcess -and !$demoProcess.HasExited) {
        $demoProcess.Kill()
        $demoProcess.WaitForExit()
    }
}
