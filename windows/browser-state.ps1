# Read-only diagnostics before explicit navigation. Emit only fixed flags.
$ErrorActionPreference = "Stop"
if ($env:RUNNER_ENVIRONMENT -ne "github-hosted" -or
    $env:GITHUB_REPOSITORY -ne "jacobamason80-lab/Sentinel-AI" -or
    $env:GITHUB_REF -ne "refs/heads/main") { throw "Disposable main build required" }
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$flags = [ordered]@{ browser = $false; welcome = $false; dashboardTab = $false
    selectedTab = $false; visiblePause = $false; unavailable = $false }
$desktop = [System.Windows.Automation.AutomationElement]::RootElement
$windows = $desktop.FindAll([System.Windows.Automation.TreeScope]::Children,
    [System.Windows.Automation.Condition]::TrueCondition)
foreach ($window in $windows) {
    try {
        $process = Get-Process -Id $window.Current.ProcessId -ErrorAction SilentlyContinue
        if (!$process -or $process.ProcessName -notin @("chrome","msedge","firefox")) { continue }
        $flags.browser = $true
        $elements = $window.FindAll([System.Windows.Automation.TreeScope]::Descendants,
            [System.Windows.Automation.Condition]::TrueCondition)
        foreach ($item in @($window) + @($elements)) {
            $info = $item.Current
            if ($info.Name -match '^(Welcome to (Microsoft Edge|Chrome|Google Chrome|Firefox)|Sign in to Chrome|Set up Microsoft Edge|Start without your data|Continue without an account)') {
                $flags.welcome = $true
            }
            if ($info.ControlType -eq [System.Windows.Automation.ControlType]::TabItem -and
                $info.Name -like '*Sentinel AI * Security overview*') {
                $flags.dashboardTab = $true
                $pattern = $null
                if ($item.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$pattern) -and $pattern.Current.IsSelected) {
                    $flags.selectedTab = $true
                }
            }
            if ($info.ControlType -eq [System.Windows.Automation.ControlType]::CheckBox -and
                $info.Name -eq 'Pause automatic refresh' -and !$info.IsOffscreen -and $info.IsEnabled) {
                $flags.visiblePause = $true
            }
        }
    } catch { $flags.unavailable = $true }
}
foreach ($key in $flags.Keys) { Write-Output "Browser check $key $($flags[$key])" }
