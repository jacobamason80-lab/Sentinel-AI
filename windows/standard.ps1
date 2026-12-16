# Only for the disposable GitHub Windows runner. No changes to log permissions.
$ErrorActionPreference = "Stop"
if ($env:GITHUB_ACTIONS -ne "true" -or $env:RUNNER_ENVIRONMENT -ne "github-hosted" -or
    $env:GITHUB_REPOSITORY -ne "jacobamason80-lab/Sentinel-AI" -or $env:GITHUB_REF -ne "refs/heads/main") {
    throw "Requires hosted main preview"
}
if (Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue) { throw "Port busy" }
$name = "Demo" + [guid]::NewGuid().ToString("N").Substring(0,12)
$stage = Join-Path $env:ProgramData $name
$account = $null
$worker = $null
try {
    $created = New-Item -Path $stage -ItemType Directory
    Copy-Item dist/SentinelAI-Preview.exe "$stage\setup.exe"
    Copy-Item windows/standard-check.ps1 $stage
    # Use the shipped query with a window ending in January 2000, before this VM existed.
    python -c "import monitor, pathlib, sys; pathlib.Path(sys.argv[1]).write_text(monitor.QUERY.replace('END_TIME', '946685700'), encoding='ascii')" "$stage\query.ps1"
    if ($LASTEXITCODE) { throw "Cannot prepare fixed window" }
    $secret = ConvertTo-SecureString (([guid]::NewGuid().ToString("N")) + 'aA7!') -AsPlainText -Force
    $account = New-LocalUser -Name $name -Password $secret
    Add-LocalGroupMember -SID 'S-1-5-32-545' -Member $account
    $credential = [pscredential]::new("$env:COMPUTERNAME\$name", $secret)
    $worker = Start-Process "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -Credential $credential -LoadUserProfile -WorkingDirectory $stage -ArgumentList "-NoProfile -NonInteractive -File standard-check.ps1 $name" -PassThru
    if (!$worker.WaitForExit(150000)) { throw "Standard test timed out" }
    if ($worker.ExitCode -ne 0) { throw "Standard account test failed at stage $($worker.ExitCode)" }
    Write-Output "Standard account passed setup, synthetic dashboard, Security query denial and uninstall"
} finally {
    if ($worker -and !$worker.HasExited) { $worker.Kill($true); $worker.WaitForExit() }
    if ($account) { Remove-LocalUser -SID $account.SID }
    if ($secret) { $secret.Dispose() }
    if ($created) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
