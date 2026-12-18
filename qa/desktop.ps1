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
$observer = (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source
$env:PATH = "$env:SystemRoot\System32;$env:SystemRoot\System32\WindowsPowerShell\v1.0"
if (Get-Command python,py -ErrorAction SilentlyContinue) { throw 'Python on path' }
$install = Start-Process $setup -ArgumentList '/VERYSILENT /NORESTART' -Wait -PassThru
if ($install.ExitCode) { throw 'Install failed' }
$shortcut = Join-Path $menu 'Synthetic demo.lnk'
$link = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut)
if ($link.TargetPath -ne "$dir\SentinelAI.exe" -or $link.Arguments -cne '--open-browser') { throw 'Incorrect demo shortcut' }
Write-Output 'RC1 verified and installed with Python excluded from PATH'
# Do not start Edge before the shortcut. Even a blank window can affect first run.
$choice = 'HKCU:\Software\Microsoft\Windows\Shell\Associations\UrlAssociations\http\UserChoice'
if ((Get-ItemPropertyValue -Path $choice -Name ProgId) -notmatch '^MSEdge') { throw 'Expected Edge' }
# Use the disposable runner's native profile for both default cases.
# Only the policy control gets a redirected profile. Never inspect profile contents.
$redirect = $env:PROFILE_CASE -eq 'suppress-welcome'
if ($env:PROFILE_CASE -notin @('default','default-existing','suppress-welcome')) { throw 'Unknown profile case' }
$policy = 'HKCU:\SOFTWARE\Policies\Microsoft\Edge'
$machine = 'HKLM:\SOFTWARE\Policies\Microsoft\Edge'
foreach ($key in @($machine,$policy)) {
    if ((Test-Path $key) -and ((Get-Item $key).GetValueNames() -contains 'UserDataDir')) {
        throw 'Existing profile policy'
    }
}
if (Get-Process -Name msedge -ErrorAction SilentlyContinue) { throw 'Edge already running' }
if ($redirect) {
    $profileDir = Join-Path $env:RUNNER_TEMP ("rc1-edge-" + [guid]::NewGuid().ToString('N'))
    if (Test-Path $profileDir) { throw 'Profile path occupied' }
    if (!(Test-Path $policy)) { New-Item -Path $policy -Force | Out-Null }
} else {
    $profileDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Edge\User Data'
    $hadState = Test-Path (Join-Path $profileDir 'Local State') -PathType Leaf
    Write-Output "Native Edge profile, state present before test: $hadState"
}
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class DesktopCheck {
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
 [DllImport("user32.dll")] public static extern IntPtr MonitorFromWindow(IntPtr h, uint flags);
 private delegate bool Visit(IntPtr h, IntPtr data);
 [DllImport("user32.dll")] private static extern bool EnumWindows(Visit visit, IntPtr data);
 [DllImport("user32.dll")] private static extern uint GetWindowThreadProcessId(IntPtr h, out uint id);
 [DllImport("user32.dll")] private static extern bool IsWindowEnabled(IntPtr h);
 [DllImport("user32.dll")] private static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] private static extern IntPtr GetWindow(IntPtr h, uint command);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)]
 private static extern int GetWindowText(IntPtr h, System.Text.StringBuilder text, int length);
 [DllImport("dwmapi.dll")] private static extern int DwmGetWindowAttribute(IntPtr h, uint key, out int value, int size);

 // Never emit captions, process IDs or handles. Include hidden dashboard windows.
 public static string[] Inspect(uint[] edgeIds) {
     var rows = new System.Collections.Generic.List<string>();
     var dashboards = new System.Collections.Generic.HashSet<IntPtr>();
     var owners = new System.Collections.Generic.List<IntPtr>();
     if (!EnumWindows((h, unused) => {
         uint id;
         GetWindowThreadProcessId(h, out id);
         if (Array.IndexOf(edgeIds, id) < 0) return true;
         var title = new System.Text.StringBuilder(512);
         GetWindowText(h, title, title.Capacity);
         bool dashboard = title.ToString().Contains("Sentinel AI") && title.ToString().Contains("Security overview");
         if (title.ToString().StartsWith("Browser readiness fixture"))
             rows.Add("Offline fixture visible=" + IsWindowVisible(h) + " enabled=" + IsWindowEnabled(h) +
                 " foreground=" + (GetForegroundWindow() == h));
         if (dashboard) dashboards.Add(h);
         bool visible = IsWindowVisible(h);
         if (!visible && !dashboard) return true;
         int cloak;
         string state = DwmGetWindowAttribute(h, 14, out cloak, 4) != 0 ? "unknown" : (cloak != 0).ToString();
         IntPtr owner = GetWindow(h, 4);
         if (visible && owner != IntPtr.Zero) owners.Add(owner);
         rows.Add("Browser window dashboard=" + dashboard + " visible=" + visible +
             " enabled=" + IsWindowEnabled(h) + " minimized=" + IsIconic(h) +
             " onScreen=" + (MonitorFromWindow(h, 0) != IntPtr.Zero) +
             " cloaked=" + state + " foreground=" + (GetForegroundWindow() == h) +
             " owned=" + (owner != IntPtr.Zero));
         return true;
     }, IntPtr.Zero)) throw new InvalidOperationException("Window enumeration failed");
     rows.Add("Browser window dashboardCount=" + dashboards.Count +
         " visibleOwnedPopup=" + owners.Exists(owner => dashboards.Contains(owner)));
     return rows.ToArray();
 }
}
'@
function Show-BrowserWindows([string]$processName = "msedge") {
    [uint32[]]$ids = @(Get-Process -Name $processName -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
    [DesktopCheck]::Inspect($ids) | Write-Output
}
if (Get-BrowserWindows) { throw 'Expected closed browsers' }
Write-Output 'No browser main window before shortcut'
function Test-ReadingRequest($stage) {
    # Observe only the verified demo process in its own console. No simulated input.
    if ($app.HasExited) { throw 'Demo exited before inspection' }
    $inspect = @'
import runpy, sys, types
inspect = runpy.run_path(sys.argv[1])['exercise']
raise SystemExit(inspect(types.SimpleNamespace(pid=int(sys.argv[2])), inspect_only=True))
'@
    $PSNativeCommandUseErrorActionPreference = $false
    & $observer -I -S -c $inspect "$PSScriptRoot\..\check_console.py" $app.Id
    switch ($LASTEXITCODE) {
        0  { Write-Output "Reading evidence $stage snapshot" }
        10 { Write-Output "Reading evidence $stage shell-only" }
        11 { Write-Output "Reading evidence $stage neither" }
        default { throw 'Demo console inspection failed' }
    }
}
function Test-UsableDashboard([string[]]$rows) {
    return ($rows -contains 'Browser window dashboard=True visible=True enabled=True minimized=False onScreen=True cloaked=False foreground=True owned=False' -and
            $rows -contains 'Browser window dashboardCount=1 visibleOwnedPopup=False')
}
# Regression: a selected tab can be disabled behind an owned dialog.
$blocked = @('Browser window dashboard=True visible=True enabled=False minimized=False onScreen=True cloaked=False foreground=False owned=False',
             'Browser window dashboardCount=1 visibleOwnedPopup=True')
if (Test-UsableDashboard $blocked) { throw 'Disabled dashboard accepted' }
function Test-Pause([ValidateSet('chrome','msedge')][string]$processName) {
    # Query repeatedly in one accessibility client. Never send global keystrokes.
    powershell.exe -NoProfile -NonInteractive -Command {
        param($browser)
        $ErrorActionPreference = 'Stop'
        Add-Type -AssemblyName UIAutomationClient
        Add-Type -AssemblyName UIAutomationTypes
        $match = [System.Windows.Automation.AndCondition]::new(
            [System.Windows.Automation.PropertyCondition]::new(
                [System.Windows.Automation.AutomationElement]::NameProperty, 'Pause automatic refresh'),
            [System.Windows.Automation.PropertyCondition]::new(
                [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
                [System.Windows.Automation.ControlType]::CheckBox))
        foreach ($attempt in 1..15) {
            $target = @(Get-Process -Name $browser | Where-Object {
                $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like '*Sentinel AI * Security overview*'
            })
            if ($target.Count -ne 1) { throw 'Expected one dashboard' }
            $root = [System.Windows.Automation.AutomationElement]::FromHandle($target[0].MainWindowHandle)
            $box = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $match)
            if ($box -and $box.Current.IsEnabled -and !$box.Current.IsOffscreen) { break }
            Start-Sleep -Milliseconds 500
        }
        if (!$box -or !$box.Current.IsEnabled -or $box.Current.IsOffscreen) {
            throw 'Pause unavailable after repeated checks'
        }
        $toggle = $box.GetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern)
        if ($toggle.Current.ToggleState -ne 'Off') { throw 'Unexpected initial pause state' }
        foreach ($expected in @('On','Off')) {
            $toggle.Toggle()
            foreach ($poll in 1..20) {
                Start-Sleep -Milliseconds 100
                if ($toggle.Current.ToggleState.ToString() -eq $expected) { break }
            }
            if ($toggle.Current.ToggleState.ToString() -ne $expected) { throw 'Pause toggle failed' }
        }
        Write-Output "Pause visible and toggled twice on query $attempt"
    } -Args $processName
    if ($LASTEXITCODE) { throw 'Shortcut accessibility check failed' }
}
function Test-ChromeRecovery {
    # Same verified synthetic instance. No browser switches or association changes.
    $chrome = Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'
    if (!(Test-Path -LiteralPath $chrome -PathType Leaf) -or
        (Get-Process chrome -ErrorAction SilentlyContinue)) { throw 'Need idle hosted Chrome' }
    $owner = @(Get-NetTCPConnection -LocalPort 8765 -State Listen)
    if ($app.HasExited -or $owner.Count -ne 1 -or $owner[0].OwningProcess -ne $app.Id -or
        $owner[0].LocalAddress -ne '127.0.0.1') { throw 'Synthetic listener changed' }
    Start-Process -FilePath $chrome -ArgumentList 'http://127.0.0.1:8765/'
    $stable = 0
    foreach ($poll in 1..60) {
        Start-Sleep -Milliseconds 500
        $rows = @(Show-BrowserWindows chrome)
        if (Test-UsableDashboard $rows) { $stable++ } else { $stable = 0 }
        if ($stable -ge 6) { break }
    }
    $rows | Write-Output
    if ($stable -lt 6) { throw 'Chrome recovery visibility unverified' }
    Test-Pause chrome
    if ($app.HasExited -or !(Test-UsableDashboard @(Show-BrowserWindows chrome))) {
        throw 'Chrome lost foreground or service'
    }
    Write-Output 'Chrome explicit recovery passed. Automatic launch remains failed.'
}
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
$fixture = $null
if ($redirect) { New-ItemProperty -Path $policy -Name UserDataDir -PropertyType String -Value $profileDir | Out-Null }
try {
    if (($redirect -and (Test-Path $profileDir)) -or (Get-Process -Name msedge -ErrorAction SilentlyContinue)) {
        throw 'Unexpected browser initialization'
    }
    $standalone = $env:PROFILE_CASE -eq 'default-existing'
    $phases = @('initial','reopen','already-open')
    if ($env:PROFILE_CASE -eq 'suppress-welcome') {
        $phases += @('restored','restored-reopen')
    }
    if ($standalone) {
        $phases = @('already-open')
    }
    if (!$redirect) {
        foreach ($key in @($machine,$policy)) {
            if ((Test-Path $key) -and ((Get-Item $key).GetValueNames() -contains 'HideFirstRunExperience')) {
                throw 'Unexpected first-run policy'
            }
        }
    }
    foreach ($phase in $phases) {
        Write-Output "Shortcut phase $phase"
        if (!$standalone -and $phase -ne 'initial') {
            if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { throw 'Listener remained' }
            $windows = @(Get-BrowserWindows)
            if ($windows.Count -ne 1 -or $windows[0].ProcessName -ne 'msedge' -or
                $windows[0].MainWindowTitle -notlike '*Sentinel AI * Security overview*') {
                throw 'Expected one demo window'
            }
            if (!$windows[0].CloseMainWindow()) { throw 'Window close refused' }
            foreach ($attempt in 1..40) {
                Start-Sleep -Milliseconds 500
                if (!(Get-Process -Name msedge -ErrorAction SilentlyContinue)) { break }
            }
            if (Get-BrowserWindows) { throw 'Browser remained visible' }
            $background = [bool](Get-Process -Name msedge -ErrorAction SilentlyContinue)
            Write-Output "Background Edge before ${phase}: $background"
            if (!(Test-Path (Join-Path $profileDir 'Local State') -PathType Leaf) -or
                ($redirect -and (Get-ItemPropertyValue -Path $policy -Name UserDataDir) -ne $profileDir)) {
                throw 'Missing original profile or redirection'
            }
        }
        if ($phase -like 'restored*') {
            # Only undo the temporary setting created by this disposable job.
            if ($background) { throw 'Full Edge shutdown unverified' }
            $setting = 'HideFirstRunExperience'
            if ($phase -eq 'restored') {
                if ($env:PROFILE_CASE -ne 'suppress-welcome' -or
                    (Get-ItemPropertyValue -Path $policy -Name $setting) -ne 1) {
                    throw 'Unexpected welcome policy state'
                }
                Remove-ItemProperty -Path $policy -Name $setting
            }
            foreach ($scope in @($machine,$policy)) {
                if ((Test-Path $scope) -and ((Get-Item $scope).GetValueNames() -contains $setting)) {
                    throw 'Welcome policy still present'
                }
            }
            if (Get-Process msedge -ErrorAction SilentlyContinue) { throw 'Edge restarted early' }
            Write-Output 'Initialized profile with Edge fully closed and welcome policy absent'
        }
        if ($phase -eq 'already-open') {
            # Never reuse a dashboard tab. Start with a known offline document.
            $edgeExe = Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'
            $fixture = Join-Path $env:RUNNER_TEMP ("ready-" + [guid]::NewGuid().ToString('N') + ".html")
            Set-Content -LiteralPath $fixture -NoNewline -Encoding ascii -Value '<!doctype html><title>Browser readiness fixture</title><p>Ready</p>'
            Start-Process -FilePath $edgeExe -ArgumentList ('"' + $fixture + '"')
            $ready = $false
            foreach ($attempt in 1..60) {
                Start-Sleep -Milliseconds 500
                $windows = @(Get-BrowserWindows)
                if ($windows.Count -ne 1 -or $windows[0].ProcessName -ne 'msedge' -or
                    $windows[0].MainWindowTitle -notlike 'Browser readiness fixture*') { continue }
                $existing = $windows[0].MainWindowHandle
                $states = @(Show-BrowserWindows)
                if ($states -contains 'Offline fixture visible=True enabled=True foreground=True' -and
                    $states -contains 'Browser window dashboardCount=0 visibleOwnedPopup=False' -and
                    $states -contains 'Browser window dashboard=False visible=True enabled=True minimized=False onScreen=True cloaked=False foreground=True owned=False') {
                    $ready = $true
                    break
                }
            }
            Show-BrowserWindows
            if (!$ready) {
                Write-Output 'Browser readiness failed before shortcut. Sentinel launch untested in this phase.'
                $visible = $false
                $selected = $false
                break
            }
            Write-Output 'Existing Edge fixture visible before shortcut with no dashboard'
        }
        Start-Process $shortcut
        $visible = Wait-Dashboard
        $initialized = Test-Path (Join-Path $profileDir 'Local State') -PathType Leaf
        Write-Output "Edge state present after shortcut launch: $initialized"
        if (!$initialized) { throw 'Edge state missing' }
        $listener = @(Get-NetTCPConnection -LocalPort 8765 -State Listen)
        if ($listener.Count -ne 1 -or $listener[0].LocalAddress -ne '127.0.0.1') { throw 'Wrong listener' }
        $app = Get-Process -Id $listener[0].OwningProcess
        if ($app.Path -ne "$dir\SentinelAI.exe") { throw 'Wrong owner' }
        try {
            $sample = Invoke-RestMethod 'http://127.0.0.1:8765/snapshot' -TimeoutSec 5
            if (!$sample.demo -or $sample.ai -or $sample.failed -ne 11 -or $sample.locked -ne 1) { throw 'Incorrect demo' }
            Write-Output "Synthetic listener verified. Dashboard on monitor: $visible"
            # Allow the accessibility tree to populate after a title first appears.
            if ($visible) { Start-Sleep -Seconds 5 }
            Test-ReadingRequest automatic
            $rows = @(Show-BrowserWindows)
            $rows | Write-Output
            $visible = $visible -and (Test-UsableDashboard $rows)
            Write-Output "Usable foreground dashboard: $visible"
            if ($phase -eq 'already-open') {
                $sameWindow = [bool](Get-BrowserWindows | Where-Object {
                    $_.MainWindowHandle -eq $existing -and $_.MainWindowTitle -like '*Sentinel AI * Security overview*'
                })
                Write-Output "Existing Edge window reused: $sameWindow"
            }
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
            $flags = powershell.exe -NoProfile -NonInteractive -File "$PSScriptRoot\..\windows\browser-state.ps1"
            if ($LASTEXITCODE) { throw 'Browser check failed' }
            $flags | Write-Output
            $selected = $flags -contains 'Browser check selectedTab True'
            if ($visible -and $selected) {
                if (!(Test-UsableDashboard @(Show-BrowserWindows))) { throw 'Dashboard lost foreground before Pause' }
                Test-Pause msedge
            }
            if (!$visible) {
                # Sample visible Edge controls after UIA activation. Never interact with onboarding.
                powershell.exe -NoProfile -NonInteractive -Command {
                    $ErrorActionPreference = 'Stop'
                    Add-Type -AssemblyName UIAutomationClient
                    Add-Type -AssemblyName UIAutomationTypes
                    foreach ($pass in 1..3) {
                        $seen = [ordered]@{ edge = $false; controls = $false; setup = $false
                            accountChoice = $false; importData = $false; errorPage = $false
                            dashboard = $false; loopbackAddress = $false; incomplete = $false }
                        foreach ($edge in Get-Process msedge -ErrorAction SilentlyContinue) {
                            if (!$edge.MainWindowHandle.ToInt64()) { continue }
                            $seen.edge = $true
                            try {
                                $root = [System.Windows.Automation.AutomationElement]::FromHandle($edge.MainWindowHandle)
                                $items = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants,
                                    [System.Windows.Automation.Condition]::TrueCondition)
                                foreach ($item in $items) {
                                    $info = $item.Current
                                    if ($info.IsOffscreen) { continue }
                                    $seen.controls = $true
                                    switch -Regex ($info.Name) {
                                        'welcome to microsoft edge|set up microsoft edge|confirm and continue|first run' { $seen.setup = $true }
                                        'without (your data|an account)|choose (a profile|an account)|sign in to sync|sign in to get started' { $seen.accountChoice = $true }
                                        'import.*(browser|browsing|data)|bring your data' { $seen.importData = $true }
                                        'ERR_CONNECTION|refused to connect|reach this page|site can.t be reached' { $seen.errorPage = $true }
                                    }
                                    if ($info.ControlType -eq [System.Windows.Automation.ControlType]::Document -and
                                        $info.Name -like '*Sentinel AI * Security overview*') { $seen.dashboard = $true }
                                    if ($info.ControlType -eq [System.Windows.Automation.ControlType]::Edit -and
                                        $info.Name -like 'Address and search bar*') {
                                        $pattern = $null
                                        if ($item.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$pattern) -and
                                            $pattern.Current.Value -match '^(https?://)?(127[.]0[.]0[.]1|localhost)([:/]|$)') {
                                            $seen.loopbackAddress = $true
                                        }
                                    }
                                }
                            } catch { $seen.incomplete = $true }
                        }
                        foreach ($key in $seen.Keys) { Write-Output "Edge diagnostic $pass $key $($seen[$key])" }
                        if ($pass -lt 3) { Start-Sleep -Seconds 1 }
                    }
                }
                if ($LASTEXITCODE) { throw 'Edge diagnostic failed' }
                # Separate explicit retry only after verifying ownership and synthetic mode.
                Test-ReadingRequest before-retry
                Start-Process 'http://127.0.0.1:8765/'
                $retry = Wait-Dashboard
                $retry = $retry -and (Test-UsableDashboard @(Show-BrowserWindows))
                Write-Output "Second shell request visible: $retry"
                Test-ReadingRequest after-retry
                Show-BrowserWindows
                if (!$retry -and $env:PROFILE_CASE -eq 'default' -and $phase -eq 'initial') {
                    Test-ChromeRecovery
                }
                if ($retry) {
                    Start-Sleep -Seconds 3
                    powershell.exe -NoProfile -NonInteractive -File "$PSScriptRoot\..\windows\browser-state.ps1"
                    if ($LASTEXITCODE) { throw 'Retry browser check failed' }
                }
            }
        } finally {
            if (!$app.HasExited) { $app.Kill(); $app.WaitForExit() }
        }
        if (!$visible -or !$selected) { break }
    }
    $remove = Start-Process "$dir\unins000.exe" -ArgumentList '/VERYSILENT /NORESTART' -Wait -PassThru
    if ($remove.ExitCode -or (Test-Path $dir) -or (Test-Path $data) -or (Test-Path $menu)) { throw 'Removal incomplete' }
    if ($phase -eq 'already-open' -and !$ready) { throw 'Usable pre-existing Edge window unverified' }
    if (!$visible -or !$selected) { throw 'Automatic visibility or tab selection unverified' }
} finally {
    if ($fixture -and (Test-Path -LiteralPath $fixture)) {
        Remove-Item -LiteralPath $fixture -ErrorAction SilentlyContinue
    }
    if ($redirect -and (Get-ItemPropertyValue -Path $policy -Name UserDataDir) -eq $profileDir) {
        Remove-ItemProperty -Path $policy -Name UserDataDir
        Write-Output 'Temporary profile policy removed'
    }
}
