# Read only the synthetic dashboard in the isolated Edge test.
$ErrorActionPreference = "Stop"
if ($env:RUNNER_ENVIRONMENT -ne "github-hosted" -or
    $env:GITHUB_REPOSITORY -ne "jacobamason80-lab/Sentinel-AI" -or
    $env:GITHUB_REF -ne "refs/heads/main") { throw "Disposable main build required" }
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
function Find-Control($root, $name, $type) {
    $label = [System.Windows.Automation.PropertyCondition]::new(
        [System.Windows.Automation.AutomationElement]::NameProperty, $name)
    $role = [System.Windows.Automation.PropertyCondition]::new(
        [System.Windows.Automation.AutomationElement]::ControlTypeProperty, $type)
    $match = [System.Windows.Automation.AndCondition]::new($label, $role)
    return $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $match)
}
foreach ($attempt in 1..8) {
    $windows = @(Get-Process -Name msedge -ErrorAction SilentlyContinue |
        Where-Object { $_.MainWindowHandle -ne 0 -and
            $_.MainWindowTitle -like "Sentinel AI * Security overview*" })
    foreach ($window in $windows) {
        $root = [System.Windows.Automation.AutomationElement]::FromHandle($window.MainWindowHandle)
        $pause = Find-Control $root "Pause automatic refresh" ([System.Windows.Automation.ControlType]::CheckBox)
        if (!$pause) { continue }
        $toggle = $pause.GetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern)
        if ($toggle.Current.ToggleState -ne [System.Windows.Automation.ToggleState]::On) { continue }
        $refresh = Find-Control $root "Refresh" ([System.Windows.Automation.ControlType]::Button)
        $pdf = Find-Control $root "Download PDF summary" ([System.Windows.Automation.ControlType]::Hyperlink)
        if ($refresh -and $refresh.Current.IsKeyboardFocusable -and $pdf -and $pdf.Current.IsEnabled) {
            Write-Output "Windows UI Automation refresh button, checked pause and PDF link passed"
            exit 0
        }
    }
    Start-Sleep -Milliseconds 400
}
throw "Dashboard controls unavailable through Windows UI Automation"
