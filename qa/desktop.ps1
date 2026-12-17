# Only on a new disposable runner. No changes to browser associations.
$ErrorActionPreference = 'Stop'
if ($env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or
    $env:GITHUB_REPOSITORY -ne 'jacobamason80-lab/Sentinel-AI' -or
    $env:GITHUB_REF -ne 'refs/heads/main') { throw 'Requires disposable hosted main job' }
$setup = "$env:RUNNER_TEMP\candidate\SentinelAI-Preview.exe"
if ((Get-FileHash $setup -Algorithm SHA256).Hash -ne 'c90672693fb93af09168a5ed949d02f26061cb7fad1fadfa8622962b681b248d') {
    throw 'Incorrect installer'
}
$dir = "$env:LOCALAPPDATA\Programs\SentinelAI"
$data = "$env:LOCALAPPDATA\SentinelAI"
$programs = [Environment]::GetFolderPath([Environment+SpecialFolder]::Programs)
$menu = Join-Path $programs 'Sentinel AI'
foreach ($path in @($dir,$data,$menu)) { if (Test-Path $path) { throw 'Existing profile' } }
function Get-BrowserWindows {
    Get-Process -Name msedge,chrome,firefox -ErrorAction SilentlyContinue |
        Where-Object { $_.MainWindowHandle -ne 0 }
}
if ((Get-BrowserWindows) -or (Get-Process SentinelAI -ErrorAction SilentlyContinue)) { throw 'Session busy' }
if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { throw 'Port busy' }
$env:PATH = "$env:SystemRoot\System32;$env:SystemRoot\System32\WindowsPowerShell\v1.0"
if (Get-Command python,py -ErrorAction SilentlyContinue) { throw 'Python on path' }
$install = Start-Process $setup -ArgumentList '/VERYSILENT /NORESTART' -Wait -PassThru
if ($install.ExitCode) { throw 'Install failed' }
$shortcut = Join-Path $menu 'Synthetic demo.lnk'
$link = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut)
if ($link.TargetPath -ne "$dir\SentinelAI.exe" -or $link.Arguments -cne '--open-browser') { throw 'Incorrect demo shortcut' }
Write-Output 'RC1 verified and installed with Python excluded from PATH'
# Only initialize the handler under test. An unrelated browser may not start.
$choice = 'HKCU:\Software\Microsoft\Windows\Shell\Associations\UrlAssociations\http\UserChoice'
if ((Get-ItemPropertyValue -Path $choice -Name ProgId) -notmatch '^MSEdge') { throw 'Expected Edge' }
$exe = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
Start-Process $exe -ArgumentList '--no-first-run --no-default-browser-check about:blank'
foreach ($i in 1..60) {
    Start-Sleep -Milliseconds 500
    $opened = @(Get-BrowserWindows | Where-Object { $_.Path -eq $exe })
    if ($opened.Count) { break }
}
if (!$opened.Count) { throw 'Blank Edge window missing' }
foreach ($window in $opened) { [void]$window.CloseMainWindow() }
Start-Sleep -Seconds 4
if (Get-BrowserWindows) { throw 'Browser remained open' }
Write-Output 'Blank browser window opened and closed'
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class DesktopCheck {
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
 [DllImport("user32.dll")] public static extern IntPtr MonitorFromWindow(IntPtr h, uint flags);
}
'@
if (Get-BrowserWindows) { throw 'Expected closed browsers' }
Write-Output 'No browser main window before shortcut'
Start-Process $shortcut
function Wait-Dashboard {
    foreach ($i in 1..60) {
        Start-Sleep -Milliseconds 500
        foreach ($window in Get-BrowserWindows) {
            $h = $window.MainWindowHandle
            if ($window.MainWindowTitle -like '*Sentinel AI * Security overview*' -and
                [DesktopCheck]::IsWindowVisible($h) -and ![DesktopCheck]::IsIconic($h) -and
                [DesktopCheck]::MonitorFromWindow($h,0) -ne [IntPtr]::Zero) { return $true }
        }
    }
    return $false
}
$visible = Wait-Dashboard
$listener = @(Get-NetTCPConnection -LocalPort 8765 -State Listen)
if ($listener.Count -ne 1 -or $listener[0].LocalAddress -ne '127.0.0.1') { throw 'Wrong listener' }
$app = Get-Process -Id $listener[0].OwningProcess
if ($app.Path -ne "$dir\SentinelAI.exe") { throw 'Wrong owner' }
try {
    $sample = Invoke-RestMethod 'http://127.0.0.1:8765/snapshot' -TimeoutSec 5
    if (!$sample.demo -or $sample.ai -or $sample.failed -ne 11 -or $sample.locked -ne 1) { throw 'Incorrect demo' }
    Write-Output "Synthetic listener verified. Dashboard on monitor: $visible"
    # Report only fixed categories, never browser titles, URLs or command lines.
    foreach ($window in Get-BrowserWindows) {
        $category = switch -Regex ($window.MainWindowTitle) {
            'Sentinel AI' { 'dashboard'; break }
            'Welcome|First Run|Get started|Set up|Sign in|Profile|Who.s using|Choose an account' { 'setup'; break }
            'New Tab|about:blank' { 'blank'; break }
            'localhost|127[.]0[.]0[.]1' { 'loopback'; break }
            '^(Microsoft Edge|Google Chrome|Mozilla Firefox)$' { 'generic'; break }
            default { 'other' }
        }
        Write-Output "Browser type $($window.ProcessName) category $category"
    }
    $association = Get-ItemPropertyValue -Path 'HKCU:\Software\Microsoft\Windows\Shell\Associations\UrlAssociations\http\UserChoice' -Name ProgId -ErrorAction SilentlyContinue
    $handler = switch -Regex ("$association") {
        '^MSEdge' { 'Edge'; break }
        '^Chrome' { 'Chrome'; break }
        '^Firefox' { 'Firefox'; break }
        default { 'unspecified' }
    }
    Write-Output "HTTP preference $handler"
    powershell.exe -NoProfile -NonInteractive -File "$PSScriptRoot\..\windows\browser-state.ps1"
    if ($LASTEXITCODE) { throw 'Browser check failed' }
    if (!$visible) {
        # Separate explicit retry only after verifying ownership and synthetic mode.
        Start-Process 'http://127.0.0.1:8765/'
        $retry = Wait-Dashboard
        Write-Output "Second shell request visible: $retry"
        if ($retry) {
            Start-Sleep -Seconds 3
            powershell.exe -NoProfile -NonInteractive -File "$PSScriptRoot\..\windows\browser-state.ps1"
            if ($LASTEXITCODE) { throw 'Retry browser check failed' }
        }
    }
} finally {
    if (!$app.HasExited) { $app.Kill(); $app.WaitForExit() }
}
$remove = Start-Process "$dir\unins000.exe" -ArgumentList '/VERYSILENT /NORESTART' -Wait -PassThru
if ($remove.ExitCode -or (Test-Path $dir) -or (Test-Path $data) -or (Test-Path $menu)) { throw 'Removal incomplete' }
if (!$visible) { throw 'Automatic visibility unverified' }
