param([Parameter(Mandatory)][string]$Expected, [switch]$Prepared)
$ErrorActionPreference = "Stop"
$stage = 10
try {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    if ($Expected -notmatch '^Demo[0-9a-f]{12}$' -or $identity.Name -ne "$env:COMPUTERNAME\$Expected" -or
        $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { exit 10 }
    # A secondary logon can inherit the parent environment. Resolve the
    # loaded profile from the authenticated account SID, not a name pattern.
    $sid = $identity.User.Value
    $profileKey = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\$sid"
    $homeDir = Get-ItemPropertyValue -LiteralPath $profileKey -Name ProfileImagePath
    if (!$homeDir -or !(Test-Path -LiteralPath $homeDir -PathType Container)) { exit 11 }
    $env:USERPROFILE = $homeDir
    $env:APPDATA = Join-Path $homeDir 'AppData\Roaming'
    $local = Join-Path $homeDir 'AppData\Local'
    if (!(Test-Path -LiteralPath $local -PathType Container)) { exit 13 }
    $env:LOCALAPPDATA = $local
    $env:TEMP = $env:TMP = Join-Path $local "Temp"
    [IO.Directory]::CreateDirectory($env:TEMP) | Out-Null
    $env:Path = "$env:SystemRoot\System32;$env:SystemRoot"
    if (!$Prepared) {
        # Recreate the shell after replacing inherited runner paths.
        & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -File $PSCommandPath $Expected -Prepared
        exit $LASTEXITCODE
    }
    $shellLocal = [Environment]::GetFolderPath('LocalApplicationData', 'DoNotVerify')
    if ($shellLocal -ne $local) { exit 14 }
    $dir = Join-Path $local "Programs\SentinelAI"
    $menu = Join-Path ([Environment]::GetFolderPath('Programs')) 'Sentinel AI'
    $key = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\SentinelAI.LocalDashboard_is1'
    if ((Test-Path $dir) -or (Test-Path $menu) -or (Test-Path $key) -or
        (Test-Path "$local\SentinelAI")) { exit 12 }
    $stage = 20
    $setup = Start-Process "$PSScriptRoot\setup.exe" -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -PassThru -Wait
    if ($setup.ExitCode -ne 0 -or !(Test-Path "$dir\SentinelAI.exe")) { exit 21 }
    function Read-Digest([string]$filePath) {
        $algorithm = [Security.Cryptography.SHA256]::Create()
        try {
            $stream = [IO.File]::OpenRead($filePath)
            try { return [BitConverter]::ToString($algorithm.ComputeHash($stream)) }
            finally { $stream.Dispose() }
        } finally { $algorithm.Dispose() }
    }
    $stage = 22
    $exe = Join-Path $dir 'SentinelAI.exe'
    $hash = Read-Digest $exe
    $shortcut = Join-Path $menu 'Synthetic demo.lnk'
    $other = Join-Path $menu 'Local monitoring.lnk'
    if (!(Test-Path $shortcut) -or !(Test-Path $other)) { exit 23 }
    # Only move files from this fresh installation in the disposable profile.
    $stage = 61
    $holding = Join-Path $local 'RepairFixture'
    if (Test-Path $holding) { exit 61 }
    [IO.Directory]::CreateDirectory($holding) | Out-Null
    $stage = 62
    [IO.File]::Move($exe, (Join-Path $holding 'held.bin'))
    $stage = 63
    [IO.File]::Move($shortcut, (Join-Path $holding 'held.lnk'))
    if ((Test-Path $exe) -or (Test-Path $shortcut)) { exit 24 }
    $stage = 25
    $repair = Start-Process "$PSScriptRoot\setup.exe" -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -PassThru -Wait
    if ($repair.ExitCode -or (Read-Digest $exe) -ne $hash) { exit 26 }
    $stage = 64
    $shell = New-Object -ComObject WScript.Shell
    foreach ($file in @($shortcut, $other)) {
        if (!(Test-Path -LiteralPath $file -PathType Leaf)) { exit 27 }
        $link = $shell.CreateShortcut($file)
        $argsExpected = if ($file -eq $shortcut) { '--open-browser' } else { '--live --open-browser' }
        if ($link.TargetPath -ne $exe -or $link.Arguments -cne $argsExpected) { exit 28 }
    }
    $stage = 65
    if ((Get-ItemPropertyValue -LiteralPath $key -Name DisplayVersion) -ne '1.0.0-rc1') { exit 29 }
    $stage = 30
    $demo = Start-Process "$dir\SentinelAI.exe" -WorkingDirectory $dir -PassThru
    try {
        $ready = $false
        foreach ($i in 1..40) {
            if ($demo.HasExited) { throw "Early exit" }
            $listeners = @(Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue)
            if ($listeners.Count) {
                if ($listeners.Count -ne 1 -or $listeners[0].OwningProcess -ne $demo.Id -or
                    $listeners[0].LocalAddress -ne "127.0.0.1") { throw "Listener mismatch" }
                $sample = Invoke-RestMethod "http://127.0.0.1:8765/snapshot" -TimeoutSec 5
                $ready = $sample.demo -and $sample.failed -eq 11 -and $sample.locked -eq 1
                break
            }
            Start-Sleep -Milliseconds 500
        }
        if (!$ready -or (Test-Path "$local\SentinelAI\history.sqlite")) { throw "Demo mismatch" }
    } finally {
        if (!$demo.HasExited) { $demo.Kill(); $demo.WaitForExit() }
    }
    $stage = 40
    $remove = Start-Process "$dir\unins000.exe" -ArgumentList "/VERYSILENT /NORESTART" -PassThru -Wait
    if ($remove.ExitCode -or (Test-Path $dir)) { exit 41 }
    if ((Test-Path $key) -or (Test-Path $menu)) { exit 42 }
    $stage = 50
    & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -File "$PSScriptRoot\query.ps1" *> $null
    if ($LASTEXITCODE -eq 0) { exit 52 }
    if ($LASTEXITCODE -eq 1) { exit 53 }
    if ($LASTEXITCODE -ne 5) { exit 54 }
    exit 0
} catch { exit $stage }
